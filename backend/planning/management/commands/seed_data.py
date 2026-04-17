"""
Commande Django pour peupler la base avec des données fictives réalistes.
Usage : python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
from planning.models import (
    CategoriePersonnel, Grade, Specialite, Soignant, SpecialiteSoignant,
    Service, UniteSoins, AffectationService,
    TypeContrat, Contrat,
    Certification, CertificationSoignant,
    TypeGarde, PosteGarde, PosteGardeCertification,
    TypeAbsence, Absence,
    ContrainteSoignant,
    TypeRegle, RegleLegale,
    AffectationGarde,
)


class Command(BaseCommand):
    help = 'Peuple la base avec des données fictives hospitalières'

    def handle(self, *args, **options):
        self.stdout.write('🏥 Initialisation des données...')

        # ── Catégories & grades
        med_cat, _ = CategoriePersonnel.objects.get_or_create(libelle='Médecin')
        inf_cat, _ = CategoriePersonnel.objects.get_or_create(libelle='Infirmier')
        as_cat, _  = CategoriePersonnel.objects.get_or_create(libelle='Aide-soignant')
        sf_cat, _  = CategoriePersonnel.objects.get_or_create(libelle='Sage-femme')

        g_int,  _ = Grade.objects.get_or_create(libelle='Interne',             defaults={'categorie': med_cat, 'niveau': 2})
        g_ph,   _ = Grade.objects.get_or_create(libelle='Praticien Hospitalier',defaults={'categorie': med_cat, 'niveau': 6})
        g_chef, _ = Grade.objects.get_or_create(libelle='Chef de Service',      defaults={'categorie': med_cat, 'niveau': 9})
        g_ide,  _ = Grade.objects.get_or_create(libelle='Infirmier DE',         defaults={'categorie': inf_cat, 'niveau': 3})
        g_ides, _ = Grade.objects.get_or_create(libelle='Infirmier Spécialisé', defaults={'categorie': inf_cat, 'niveau': 5})
        g_as,   _ = Grade.objects.get_or_create(libelle='Aide-soignant',        defaults={'categorie': as_cat,  'niveau': 2})
        g_sf,   _ = Grade.objects.get_or_create(libelle='Sage-femme DE',        defaults={'categorie': sf_cat,  'niveau': 5})

        # ── Spécialités
        cardio,   _ = Specialite.objects.get_or_create(libelle='Cardiologie')
        urg,      _ = Specialite.objects.get_or_create(libelle='Urgences')
        ped,      _ = Specialite.objects.get_or_create(libelle='Pédiatrie')
        rea,      _ = Specialite.objects.get_or_create(libelle='Réanimation')
        chir_c,   _ = Specialite.objects.get_or_create(libelle='Chirurgie cardiaque', defaults={'parent': cardio})
        ped_card, _ = Specialite.objects.get_or_create(libelle='Cardiologie pédiatrique', defaults={'parent': ped})

        # ── Services
        svc_urg,  _ = Service.objects.get_or_create(code='URG',  defaults={'libelle': 'Urgences',    'niveau_criticite': 5, 'capacite_lits': 30})
        svc_card, _ = Service.objects.get_or_create(code='CARD', defaults={'libelle': 'Cardiologie', 'niveau_criticite': 4, 'capacite_lits': 25})
        svc_ped,  _ = Service.objects.get_or_create(code='PED',  defaults={'libelle': 'Pédiatrie',   'niveau_criticite': 4, 'capacite_lits': 20})
        svc_rea,  _ = Service.objects.get_or_create(code='REAS', defaults={'libelle': 'Réanimation', 'niveau_criticite': 5, 'capacite_lits': 15})
        svc_mat,  _ = Service.objects.get_or_create(code='MAT',  defaults={'libelle': 'Maternité',   'niveau_criticite': 3, 'capacite_lits': 20})

        # ── Unités
        u_urga, _ = UniteSoins.objects.get_or_create(code='URG-A', defaults={'libelle': 'Urgences adultes',      'service': svc_urg,  'capacite_lits': 20})
        u_urgp, _ = UniteSoins.objects.get_or_create(code='URG-P', defaults={'libelle': 'Urgences pédiatriques', 'service': svc_urg,  'capacite_lits': 10})
        u_c1,   _ = UniteSoins.objects.get_or_create(code='CARD-1',defaults={'libelle': 'Cardiologie USIC',      'service': svc_card, 'capacite_lits': 12})
        u_rea,  _ = UniteSoins.objects.get_or_create(code='REAS-1',defaults={'libelle': 'Réanimation adultes',   'service': svc_rea,  'capacite_lits': 10})
        u_mat,  _ = UniteSoins.objects.get_or_create(code='MAT-1', defaults={'libelle': 'Maternité',             'service': svc_mat,  'capacite_lits': 20})

        # ── Types de contrats
        cdi,  _ = TypeContrat.objects.get_or_create(libelle='CDI',      defaults={'heures_hebdo_max': 39, 'droit_conges': True,  'eligible_garde_nuit': True})
        cdd,  _ = TypeContrat.objects.get_or_create(libelle='CDD',      defaults={'heures_hebdo_max': 35, 'droit_conges': True,  'eligible_garde_nuit': True})
        stage,_ = TypeContrat.objects.get_or_create(libelle='Stage',    defaults={'heures_hebdo_max': 35, 'droit_conges': False, 'eligible_garde_nuit': False})
        vac,  _ = TypeContrat.objects.get_or_create(libelle='Vacation', defaults={'heures_hebdo_max': 24, 'droit_conges': False, 'eligible_garde_nuit': False})

        # ── Certifications
        rcp,   _ = Certification.objects.get_or_create(code='RCP',    defaults={'libelle': 'Réanimation cardio-pulmonaire',        'duree_validite_mois': 24})
        afgsu, _ = Certification.objects.get_or_create(code='AFGSU',  defaults={'libelle': 'Attestation formation gestes urgences', 'duree_validite_mois': 48})
        iade,  _ = Certification.objects.get_or_create(code='IADE',   defaults={'libelle': 'Infirmier anesthésiste DE',             'duree_validite_mois': 60})
        puer,  _ = Certification.objects.get_or_create(code='PUER',   defaults={'libelle': 'Urgences pédiatriques',                 'duree_validite_mois': 36})
        defi,  _ = Certification.objects.get_or_create(code='DEFI',   defaults={'libelle': 'Défibrillation externe automatisée',    'duree_validite_mois': 24})
        triage,_ = Certification.objects.get_or_create(code='TRIAGE', defaults={'libelle': 'Triage aux urgences',                   'duree_validite_mois': 24})

        # ── Soignants
        def mk_soignant(mat, nom, prenom, ddn, grade, email, embauche):
            s, _ = Soignant.objects.get_or_create(
                matricule=mat,
                defaults={'nom': nom, 'prenom': prenom, 'date_naissance': ddn,
                          'grade': grade, 'email': email, 'date_embauche': embauche}
            )
            return s

        s1  = mk_soignant('MED001', 'Dupont',  'Claire',   date(1978,3,15),  g_ph,   'c.dupont@hopital.fr',  date(2005,9,1))
        s2  = mk_soignant('MED002', 'Leblanc', 'Antoine',  date(1985,7,22),  g_ph,   'a.leblanc@hopital.fr', date(2012,1,15))
        s3  = mk_soignant('MED003', 'Martin',  'Sophie',   date(1972,11,8),  g_chef, 's.martin@hopital.fr',  date(2000,4,1))
        s4  = mk_soignant('INF001', 'Bernard', 'Julie',    date(1990,5,30),  g_ide,  'j.bernard@hopital.fr', date(2015,6,1))
        s5  = mk_soignant('INF002', 'Moreau',  'Thomas',   date(1988,2,14),  g_ide,  't.moreau@hopital.fr',  date(2013,9,1))
        s6  = mk_soignant('INF003', 'Petit',   'Isabelle', date(1993,9,1),   g_ides, 'i.petit@hopital.fr',   date(2018,3,1))
        s7  = mk_soignant('INF004', 'Durand',  'Kevin',    date(1995,12,20), g_ide,  'k.durand@hopital.fr',  date(2020,7,1))
        s8  = mk_soignant('AS001',  'Girard',  'Marie',    date(1992,4,11),  g_as,   'm.girard@hopital.fr',  date(2017,2,1))
        s9  = mk_soignant('SF001',  'Robert',  'Pauline',  date(1986,8,3),   g_sf,   'p.robert@hopital.fr',  date(2010,11,1))
        s10 = mk_soignant('MED004', 'Simon',   'Éric',     date(1980,1,25),  g_ph,   'e.simon@hopital.fr',   date(2008,5,15))

        # Responsables de services
        svc_urg.responsable  = s2; svc_urg.save()
        svc_card.responsable = s3; svc_card.save()
        svc_mat.responsable  = s9; svc_mat.save()

        # ── Contrats
        today = date.today()
        for soignant, tc in [(s1,cdi),(s2,cdi),(s3,cdi),(s4,cdi),(s5,cdi),
                              (s6,cdi),(s7,cdd),(s8,cdi),(s9,cdi),(s10,cdi)]:
            Contrat.objects.get_or_create(
                soignant=soignant, est_actif=True,
                defaults={'type_contrat': tc, 'date_debut': soignant.date_embauche, 'pourcentage_temps': 100}
            )

        # ── Affectations service
        for soignant, service in [(s1,svc_card),(s2,svc_urg),(s3,svc_card),(s4,svc_urg),
                                   (s5,svc_ped),(s6,svc_rea),(s7,svc_urg),(s8,svc_urg),
                                   (s9,svc_mat),(s10,svc_urg)]:
            AffectationService.objects.get_or_create(
                soignant=soignant, service=service, date_fin=None,
                defaults={'date_debut': soignant.date_embauche, 'est_principale': True}
            )

        # ── Certifications soignants
        exp_valide = today + timedelta(days=365)
        exp_bientot = today + timedelta(days=20)  # expire bientôt (pour Q-05)
        exp_expire  = today - timedelta(days=30)  # déjà expirée

        certs_data = [
            (s2, rcp,   today - timedelta(days=200), exp_valide),
            (s2, afgsu, today - timedelta(days=200), exp_valide),
            (s2, triage,today - timedelta(days=200), exp_valide),
            (s4, rcp,   today - timedelta(days=100), exp_valide),
            (s4, afgsu, today - timedelta(days=100), exp_valide),
            (s4, triage,today - timedelta(days=100), exp_valide),
            (s5, rcp,   today - timedelta(days=300), exp_valide),
            (s5, puer,  today - timedelta(days=300), exp_valide),
            (s6, rcp,   today - timedelta(days=150), exp_valide),
            (s6, iade,  today - timedelta(days=150), exp_valide),
            (s1, rcp,   today - timedelta(days=700), exp_bientot),  # expire bientôt
            (s1, defi,  today - timedelta(days=700), exp_bientot),
            (s10, rcp,  today - timedelta(days=400), exp_expire),   # expirée
        ]
        for soin, cert, d_obt, d_exp in certs_data:
            CertificationSoignant.objects.get_or_create(
                soignant=soin, certification=cert,
                defaults={'date_obtention': d_obt, 'date_expiration': d_exp, 'organisme': 'CHU Formation'}
            )

        # ── Types de gardes
        tg_mat, _ = TypeGarde.objects.get_or_create(libelle='Matin',         defaults={'duree_heures': 8,  'est_garde_nuit': False, 'est_week_end': False, 'repos_suivant_heures': 11})
        tg_apm, _ = TypeGarde.objects.get_or_create(libelle='Après-midi',    defaults={'duree_heures': 8,  'est_garde_nuit': False, 'est_week_end': False, 'repos_suivant_heures': 11})
        tg_nuit,_ = TypeGarde.objects.get_or_create(libelle='Nuit',          defaults={'duree_heures': 12, 'est_garde_nuit': True,  'est_week_end': False, 'repos_suivant_heures': 12, 'majoration_salaire_pct': 25})
        tg_we,  _ = TypeGarde.objects.get_or_create(libelle='Week-end jour', defaults={'duree_heures': 8,  'est_garde_nuit': False, 'est_week_end': True,  'repos_suivant_heures': 11, 'majoration_salaire_pct': 10})
        tg_wen, _ = TypeGarde.objects.get_or_create(libelle='Week-end nuit', defaults={'duree_heures': 12, 'est_garde_nuit': True,  'est_week_end': True,  'repos_suivant_heures': 12, 'majoration_salaire_pct': 35})
        tg_ast, _ = TypeGarde.objects.get_or_create(libelle='Astreinte',     defaults={'duree_heures': 12, 'est_garde_nuit': False, 'est_astreinte': True, 'repos_suivant_heures': 0,  'majoration_salaire_pct': 15})

        # ── Postes de garde
        p1, _ = PosteGarde.objects.get_or_create(unite=u_urga, type_garde=tg_mat, heure_debut='07:00', heure_fin='15:00',
                    defaults={'nb_soignants_min': 3, 'nb_soignants_max': 6})
        p2, _ = PosteGarde.objects.get_or_create(unite=u_urga, type_garde=tg_apm, heure_debut='15:00', heure_fin='23:00',
                    defaults={'nb_soignants_min': 3, 'nb_soignants_max': 6})
        p3, _ = PosteGarde.objects.get_or_create(unite=u_urga, type_garde=tg_nuit, heure_debut='23:00', heure_fin='07:00',
                    defaults={'nb_soignants_min': 2, 'nb_soignants_max': 4})
        p4, _ = PosteGarde.objects.get_or_create(unite=u_urgp, type_garde=tg_mat, heure_debut='07:00', heure_fin='15:00',
                    defaults={'nb_soignants_min': 1, 'nb_soignants_max': 3})
        p5, _ = PosteGarde.objects.get_or_create(unite=u_c1,   type_garde=tg_nuit, heure_debut='23:00', heure_fin='07:00',
                    defaults={'nb_soignants_min': 2, 'nb_soignants_max': 3})
        p6, _ = PosteGarde.objects.get_or_create(unite=u_rea,  type_garde=tg_nuit, heure_debut='23:00', heure_fin='07:00',
                    defaults={'nb_soignants_min': 2, 'nb_soignants_max': 3})
        p7, _ = PosteGarde.objects.get_or_create(unite=u_mat,  type_garde=tg_mat, heure_debut='07:00', heure_fin='15:00',
                    defaults={'nb_soignants_min': 2, 'nb_soignants_max': 4})

        # Certifications requises par postes
        for poste, certs in [
            (p1, [rcp, triage]),
            (p2, [rcp]),
            (p3, [rcp, afgsu]),
            (p4, [puer]),
            (p5, [rcp, defi]),
            (p6, [rcp, iade]),
            (p7, [rcp]),
        ]:
            poste.certifications_requises.set(certs)

        # ── Types d'absence
        ta_ca,  _ = TypeAbsence.objects.get_or_create(libelle='Congé annuel',        defaults={'est_planifiee': True,  'impact_quota_gardes': False})
        ta_mal, _ = TypeAbsence.objects.get_or_create(libelle='Maladie',             defaults={'est_planifiee': False, 'impact_quota_gardes': True})
        ta_mat, _ = TypeAbsence.objects.get_or_create(libelle='Congé maternité',     defaults={'est_planifiee': True,  'impact_quota_gardes': True})
        ta_for, _ = TypeAbsence.objects.get_or_create(libelle='Formation',           defaults={'est_planifiee': True,  'impact_quota_gardes': False})
        ta_acc, _ = TypeAbsence.objects.get_or_create(libelle='Accident du travail', defaults={'est_planifiee': False, 'impact_quota_gardes': True})

        # ── Absences
        # Absence passée
        Absence.objects.get_or_create(
            soignant=s1, type_absence=ta_ca,
            date_debut=today - timedelta(days=20),
            date_fin_prevue=today - timedelta(days=10),
            defaults={'date_fin_reelle': today - timedelta(days=10)}
        )
        # Absence future
        Absence.objects.get_or_create(
            soignant=s4, type_absence=ta_ca,
            date_debut=today + timedelta(days=5),
            date_fin_prevue=today + timedelta(days=12),
            defaults={}
        )
        # Absence en cours
        Absence.objects.get_or_create(
            soignant=s5, type_absence=ta_mat,
            date_debut=today - timedelta(days=30),
            date_fin_prevue=today + timedelta(days=150),
            defaults={}
        )

        # ── Contraintes soignants
        ContrainteSoignant.objects.get_or_create(
            soignant=s4, type_contrainte='imperative',
            description='Contrainte transport vendredi matin',
            defaults={'jour_semaine': 5, 'type_garde': tg_mat, 'est_exclusion': True,
                      'date_debut_validite': today - timedelta(days=90)}
        )
        ContrainteSoignant.objects.get_or_create(
            soignant=s8, type_contrainte='imperative',
            description='Ne peut pas travailler le vendredi (raisons religieuses)',
            defaults={'jour_semaine': 5, 'est_exclusion': True,
                      'date_debut_validite': today - timedelta(days=180)}
        )

        # ── Règles légales
        tr1, _ = TypeRegle.objects.get_or_create(code='DUREE_HEBDO_MAX',    defaults={'libelle': 'Durée maximale hebdomadaire'})
        tr2, _ = TypeRegle.objects.get_or_create(code='REPOS_ENTRE_GARDES', defaults={'libelle': 'Repos obligatoire entre deux gardes'})
        tr3, _ = TypeRegle.objects.get_or_create(code='NUITS_CONSEC_MAX',   defaults={'libelle': 'Nuits consécutives max'})

        RegleLegale.objects.get_or_create(type_regle=tr1, date_application=date(2004,1,1),
            defaults={'valeur_numerique': 48, 'unite_mesure': 'heures', 'source_legale': 'Directive 2003/88/CE'})
        RegleLegale.objects.get_or_create(type_regle=tr2, date_application=date(2004,1,1),
            defaults={'valeur_numerique': 11, 'unite_mesure': 'heures', 'source_legale': 'Code du travail Art. D3131-1'})
        RegleLegale.objects.get_or_create(type_regle=tr3, date_application=date(2010,1,1),
            defaults={'valeur_numerique': 5,  'unite_mesure': 'nuits',  'source_legale': 'Convention collective'})

        # ── Quelques affectations de garde pour demo
        tomorrow = today + timedelta(days=1)
        AffectationGarde.objects.get_or_create(soignant=s2, poste_garde=p1, date_garde=tomorrow, defaults={'est_confirme': True})
        AffectationGarde.objects.get_or_create(soignant=s4, poste_garde=p1, date_garde=tomorrow, defaults={'est_confirme': True})
        AffectationGarde.objects.get_or_create(soignant=s10, poste_garde=p1, date_garde=tomorrow, defaults={'est_confirme': False})

        self.stdout.write(self.style.SUCCESS('✅ Base de données peuplée avec succès !'))
