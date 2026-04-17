"""
Moteur de validation des contraintes dures.
Appelé avant chaque création/modification d'affectation de garde.
"""
from datetime import timedelta, datetime, time
from django.db import models as dj_models
from django.utils import timezone

from .exceptions import ContrainteViolationError


def _combine(date, t):
    """Combine une date et une heure en datetime (minuit = lendemain pour les nuits)."""
    return datetime.combine(date, t)


def valider_affectation(soignant, poste_garde, date_garde, exclude_id=None):
    """
    Valide toutes les contraintes dures pour une affectation candidate.
    Lève ContrainteViolationError à la première violation détectée.
    """
    from .models import (
        AffectationGarde, Absence, CertificationSoignant,
        Contrat, ContrainteSoignant, RegleLegale
    )

    # ─── 1. Soignant actif ───────────────────────────────────────────────────
    if not soignant.est_actif:
        raise ContrainteViolationError(
            f"{soignant} n'est plus actif dans le système.",
            code='SOIGNANT_INACTIF'
        )

    # ─── 2. Absence déclarée ─────────────────────────────────────────────────
    absences = Absence.objects.filter(
        soignant=soignant,
        date_debut__lte=date_garde,
    ).filter(
        dj_models.Q(date_fin_reelle__isnull=True, date_fin_prevue__gte=date_garde) |
        dj_models.Q(date_fin_reelle__gte=date_garde)
    )
    if absences.exists():
        abs_info = absences.first()
        raise ContrainteViolationError(
            f"{soignant} est absent(e) le {date_garde} "
            f"({abs_info.type_absence} du {abs_info.date_debut} au {abs_info.date_fin_prevue}).",
            code='ABSENCE_DECLAREE',
            details={'absence': str(abs_info)}
        )

    # ─── 3. Contrat actif et éligibilité garde de nuit ───────────────────────
    contrat = Contrat.objects.filter(soignant=soignant, est_actif=True).first()
    if not contrat:
        raise ContrainteViolationError(
            f"{soignant} n'a pas de contrat actif.",
            code='SANS_CONTRAT'
        )
    if poste_garde.type_garde.est_garde_nuit and not contrat.type_contrat.eligible_garde_nuit:
        raise ContrainteViolationError(
            f"Le contrat '{contrat.type_contrat}' de {soignant} "
            f"n'est pas éligible aux gardes de nuit.",
            code='CONTRAT_NUIT_INTERDIT',
            details={'type_contrat': contrat.type_contrat.libelle}
        )

    # ─── 4. Certifications requises non expirées ──────────────────────────────
    certs_requises = poste_garde.certifications_requises.all()
    for cert in certs_requises:
        cs = CertificationSoignant.objects.filter(
            soignant=soignant,
            certification=cert,
            date_expiration__gte=date_garde
        ).first()
        if not cs:
            raise ContrainteViolationError(
                f"{soignant} ne possède pas la certification requise '{cert.libelle}' "
                f"(ou elle est expirée à la date du {date_garde}).",
                code='CERTIFICATION_MANQUANTE',
                details={'certification': cert.code, 'certification_libelle': cert.libelle}
            )

    # ─── 5. Chevauchement horaire avec d'autres affectations ─────────────────
    debut_new = _combine(date_garde, poste_garde.heure_debut)
    fin_new = _combine(date_garde, poste_garde.heure_fin)
    # Garde de nuit : fin le lendemain
    if fin_new <= debut_new:
        fin_new += timedelta(days=1)

    qs_meme_jour = AffectationGarde.objects.filter(
        soignant=soignant,
        date_garde__in=[date_garde, date_garde - timedelta(days=1), date_garde + timedelta(days=1)]
    )
    if exclude_id:
        qs_meme_jour = qs_meme_jour.exclude(pk=exclude_id)

    for aff in qs_meme_jour:
        debut_ex = _combine(aff.date_garde, aff.poste_garde.heure_debut)
        fin_ex = _combine(aff.date_garde, aff.poste_garde.heure_fin)
        if fin_ex <= debut_ex:
            fin_ex += timedelta(days=1)
        # Chevauchement : les intervalles se recoupent
        if debut_new < fin_ex and fin_new > debut_ex:
            raise ContrainteViolationError(
                f"Chevauchement horaire détecté : {soignant} est déjà affecté(e) "
                f"le {aff.date_garde} de {aff.poste_garde.heure_debut} à {aff.poste_garde.heure_fin}.",
                code='CHEVAUCHEMENT_HORAIRE',
                details={
                    'conflit_date': str(aff.date_garde),
                    'conflit_poste': str(aff.poste_garde),
                }
            )

    # ─── 6. Repos obligatoire après garde de nuit ────────────────────────────
    repos_min = RegleLegale.get_valeur('REPOS_ENTRE_GARDES', date_garde) or 11.0
    qs_recentes = AffectationGarde.objects.filter(
        soignant=soignant,
        date_garde__gte=date_garde - timedelta(days=2),
        date_garde__lt=date_garde
    )
    if exclude_id:
        qs_recentes = qs_recentes.exclude(pk=exclude_id)

    for aff_prec in qs_recentes:
        if aff_prec.poste_garde.type_garde.est_garde_nuit:
            fin_prec = _combine(aff_prec.date_garde, aff_prec.poste_garde.heure_fin)
            if fin_prec <= _combine(aff_prec.date_garde, aff_prec.poste_garde.heure_debut):
                fin_prec += timedelta(days=1)
            delta_heures = (debut_new - fin_prec).total_seconds() / 3600
            if delta_heures < repos_min:
                raise ContrainteViolationError(
                    f"Repos insuffisant après garde de nuit du {aff_prec.date_garde} : "
                    f"{delta_heures:.1f}h de repos au lieu des {repos_min}h réglementaires.",
                    code='REPOS_INSUFFISANT',
                    details={
                        'repos_effectif_heures': round(delta_heures, 1),
                        'repos_requis_heures': repos_min,
                    }
                )

    # ─── 7. Quota hebdomadaire d'heures ──────────────────────────────────────
    heures_max_hebdo = RegleLegale.get_valeur('DUREE_HEBDO_MAX', date_garde) or 48.0
    # Semaine ISO (lundi–dimanche)
    debut_semaine = date_garde - timedelta(days=date_garde.weekday())
    fin_semaine = debut_semaine + timedelta(days=6)
    affectations_semaine = AffectationGarde.objects.filter(
        soignant=soignant,
        date_garde__range=(debut_semaine, fin_semaine)
    )
    if exclude_id:
        affectations_semaine = affectations_semaine.exclude(pk=exclude_id)

    heures_semaine = sum(
        float(a.poste_garde.type_garde.duree_heures) for a in affectations_semaine
    )
    heures_semaine += float(poste_garde.type_garde.duree_heures)

    if heures_semaine > heures_max_hebdo:
        raise ContrainteViolationError(
            f"Dépassement du quota hebdomadaire : {heures_semaine}h cette semaine "
            f"(maximum autorisé : {heures_max_hebdo}h).",
            code='QUOTA_HEBDO_DEPASSE',
            details={
                'heures_semaine': heures_semaine,
                'heures_max': heures_max_hebdo,
            }
        )

    # ─── 8. Contraintes impératives déclarées ────────────────────────────────
    contraintes_imp = ContrainteSoignant.objects.filter(
        soignant=soignant,
        type_contrainte='imperative',
        est_exclusion=True,
        date_debut_validite__lte=date_garde,
    ).filter(
        dj_models.Q(date_fin_validite__isnull=True) | dj_models.Q(date_fin_validite__gte=date_garde)
    )
    jour_semaine = date_garde.isoweekday()  # 1=lundi, 7=dimanche

    for contrainte in contraintes_imp:
        jour_match = (contrainte.jour_semaine is None or contrainte.jour_semaine == jour_semaine)
        type_match = (contrainte.type_garde is None or contrainte.type_garde == poste_garde.type_garde)
        if jour_match and type_match:
            raise ContrainteViolationError(
                f"Contrainte impérative violée pour {soignant} : {contrainte.description}",
                code='CONTRAINTE_IMPERATIVE',
                details={'contrainte': contrainte.description}
            )

    # ─── 9. Seuil de sécurité du service (vérification après affectation) ─────
    # Cette règle vérifie que le service n'est PAS déjà sous le seuil min
    # (on ne peut pas retirer un soignant si ça fait descendre sous le min)
    # Dans le contexte d'ajout, on vérifie plutôt que le max n'est pas dépassé
    affectes_poste = AffectationGarde.objects.filter(
        poste_garde=poste_garde,
        date_garde=date_garde
    )
    if exclude_id:
        affectes_poste = affectes_poste.exclude(pk=exclude_id)

    if affectes_poste.count() >= poste_garde.nb_soignants_max:
        raise ContrainteViolationError(
            f"Le poste est déjà complet : {poste_garde.nb_soignants_max} soignants maximum "
            f"ont déjà été affectés le {date_garde}.",
            code='POSTE_COMPLET',
            details={
                'nb_max': poste_garde.nb_soignants_max,
                'nb_actuel': affectes_poste.count(),
            }
        )

    return True  # Toutes les contraintes passées
