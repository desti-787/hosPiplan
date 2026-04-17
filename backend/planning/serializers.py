from rest_framework import serializers
from .models import (
    Soignant, Grade, CategoriePersonnel, Specialite,
    Service, UniteSoins, TypeGarde, PosteGarde,
    Certification, CertificationSoignant,
    Contrat, TypeContrat,
    Absence, TypeAbsence,
    AffectationGarde,
    PretInterService,
    ContrainteSoignant,
)


# ── Référentiels légers (lecture seule) ──────────────────────────────────────

class CategoriePersonnelSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_categorie', read_only=True)

    class Meta:
        model = CategoriePersonnel
        fields = ['id', 'libelle', 'description']


class GradeSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_grade', read_only=True)
    categorie = serializers.PrimaryKeyRelatedField(source='id_categorie', read_only=True)
    categorie_libelle = serializers.CharField(source='id_categorie.libelle', read_only=True)

    class Meta:
        model = Grade
        fields = ['id', 'libelle', 'categorie', 'categorie_libelle', 'niveau']


class SpecialiteSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_specialite', read_only=True)
    parent = serializers.PrimaryKeyRelatedField(source='id_specialite_parent', read_only=True)
    parent_libelle = serializers.CharField(source='id_specialite_parent.libelle', read_only=True)

    class Meta:
        model = Specialite
        fields = ['id', 'libelle', 'parent', 'parent_libelle']


class TypeContratSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_type_contrat', read_only=True)

    class Meta:
        model = TypeContrat
        fields = ['id', 'libelle', 'heures_hebdo_max', 'droit_conges', 'eligible_garde_nuit', 'description']


class TypeAbsenceSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_type_absence', read_only=True)

    class Meta:
        model = TypeAbsence
        fields = ['id', 'libelle', 'est_planifiee', 'impact_quota_gardes', 'description']


class TypeGardeSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_type_garde', read_only=True)

    class Meta:
        model = TypeGarde
        fields = ['id', 'libelle', 'duree_heures', 'majoration_salaire_pct', 'repos_suivant_heures', 'est_garde_nuit', 'est_week_end', 'est_astreinte', 'description']


class ServiceSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_service', read_only=True)
    responsable = serializers.PrimaryKeyRelatedField(source='id_responsable', read_only=True)

    class Meta:
        model = Service
        fields = ['id', 'code', 'libelle', 'niveau_criticite', 'capacite_lits', 'responsable']


class UniteSoinsSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_unite', read_only=True)
    service = serializers.PrimaryKeyRelatedField(source='id_service', read_only=True)
    service_libelle = serializers.CharField(source='id_service.libelle', read_only=True)

    class Meta:
        model = UniteSoins
        fields = ['id', 'code', 'libelle', 'service', 'service_libelle', 'capacite_lits']


class CertificationSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_certification', read_only=True)

    class Meta:
        model = Certification
        fields = ['id', 'code', 'libelle', 'duree_validite_mois']


# ── Soignants ────────────────────────────────────────────────────────────────

class ContratSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_contrat', read_only=True)
    type_contrat = serializers.PrimaryKeyRelatedField(source='id_type_contrat', read_only=True)
    type_contrat_libelle = serializers.CharField(source='id_type_contrat.libelle', read_only=True)

    class Meta:
        model = Contrat
        fields = ['id', 'type_contrat', 'type_contrat_libelle', 'date_debut', 'date_fin',
                  'pourcentage_temps', 'est_actif']


class CertificationSoignantSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_cert_soignant', read_only=True)
    certification = serializers.PrimaryKeyRelatedField(source='id_certification', read_only=True)
    certification_libelle = serializers.CharField(source='id_certification.libelle', read_only=True)
    certification_code = serializers.CharField(source='id_certification.code', read_only=True)
    est_valide = serializers.BooleanField(read_only=True)

    class Meta:
        model = CertificationSoignant
        fields = ['id', 'certification', 'certification_code', 'certification_libelle',
                  'date_obtention', 'date_expiration', 'organisme', 'est_valide']


class SoignantListSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_soignant', read_only=True)
    grade = serializers.PrimaryKeyRelatedField(source='id_grade', read_only=True)
    grade_libelle = serializers.CharField(source='id_grade.libelle', read_only=True)
    categorie_libelle = serializers.CharField(source='id_grade.id_categorie.libelle', read_only=True)

    class Meta:
        model = Soignant
     
        fields = ['id', 'matricule', 'nom', 'prenom', 'grade', 'grade_libelle',
                 'categorie_libelle', 'email', 'telephone', 'est_actif', 'date_embauche']


class SoignantDetailSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_soignant', read_only=True)
    grade = serializers.PrimaryKeyRelatedField(source='id_grade', read_only=True)
    grade_libelle = serializers.CharField(source='id_grade.libelle', read_only=True)
    categorie_libelle = serializers.CharField(source='id_grade.id_categorie.libelle', read_only=True)
    contrat_actif = serializers.SerializerMethodField()
    certifications = CertificationSoignantSerializer(source='certificationsoignant_set', many=True, read_only=True)

    class Meta:
        model = Soignant
        fields = ['id', 'matricule', 'nom', 'prenom', 'date_naissance',
                  'grade', 'grade_libelle', 'categorie_libelle',
                  'email', 'telephone', 'adresse', 'est_actif', 'date_embauche',
                  'contrat_actif', 'certifications']

    def get_contrat_actif(self, obj):
        c = obj.contrat if getattr(obj, 'contrat', None) and obj.contrat.est_actif else None
        return ContratSerializer(c).data if c else None


class SoignantWriteSerializer(serializers.ModelSerializer):
    grade = serializers.PrimaryKeyRelatedField(source='id_grade', queryset=Grade.objects.all())

    class Meta:
        model = Soignant
        fields = ['matricule', 'nom', 'prenom', 'date_naissance', 'grade',
                  'email', 'telephone', 'adresse', 'est_actif', 'date_embauche']

    def validate_matricule(self, value):
        qs = Soignant.objects.filter(matricule=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Ce matricule est déjà utilisé.")
        return value


# ── Postes de garde ──────────────────────────────────────────────────────────

class PosteGardeSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_poste_garde', read_only=True)
    unite = serializers.PrimaryKeyRelatedField(source='id_unite', queryset=UniteSoins.objects.all())
    type_garde = serializers.PrimaryKeyRelatedField(source='id_type_garde', queryset=TypeGarde.objects.all())
    unite_libelle = serializers.CharField(source='id_unite.libelle', read_only=True)
    service_libelle = serializers.CharField(source='id_unite.id_service.libelle', read_only=True)
    type_garde_libelle = serializers.CharField(source='id_type_garde.libelle', read_only=True)
    certifications_requises = serializers.SerializerMethodField()
    nb_affectes_aujourd_hui = serializers.SerializerMethodField()

    class Meta:
        model = PosteGarde
        fields = ['id', 'unite', 'unite_libelle', 'service_libelle',
                  'type_garde', 'type_garde_libelle',
                  'heure_debut', 'heure_fin',
                  'nb_soignants_min', 'nb_soignants_max',
                  'est_actif', 'certifications_requises',
                  'nb_affectes_aujourd_hui']

    def get_nb_affectes_aujourd_hui(self, obj):
        from django.utils import timezone
        return obj.affectationgarde_set.filter(date_garde=timezone.now().date()).count()

    def get_certifications_requises(self, obj):
        # Kept for frontend compatibility; this schema uses an explicit through table.
        return []


# ── Absences ─────────────────────────────────────────────────────────────────

class AbsenceSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_absence', read_only=True)
    soignant = serializers.PrimaryKeyRelatedField(source='id_soignant', queryset=Soignant.objects.all())
    type_absence = serializers.PrimaryKeyRelatedField(source='id_type_absence', queryset=TypeAbsence.objects.all())
    type_absence_libelle = serializers.CharField(source='id_type_absence.libelle', read_only=True)
    soignant_nom = serializers.SerializerMethodField()

    class Meta:
        model = Absence
        fields = ['id', 'soignant', 'soignant_nom', 'type_absence', 'type_absence_libelle',
                  'date_debut', 'date_fin_prevue', 'date_fin_reelle', 'motif']

    def get_soignant_nom(self, obj):
        return f"{obj.id_soignant.prenom} {obj.id_soignant.nom}"

    def validate(self, data):
        debut = data.get('date_debut') or (self.instance.date_debut if self.instance else None)
        fin = data.get('date_fin_prevue') or (self.instance.date_fin_prevue if self.instance else None)
        if debut and fin and fin < debut:
            raise serializers.ValidationError(
                "La date de fin prévisionnelle ne peut pas être antérieure à la date de début."
            )
        return data


# ── Affectations de garde ────────────────────────────────────────────────────

class AffectationGardeReadSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='id_affectation_garde', read_only=True)
    soignant = serializers.PrimaryKeyRelatedField(source='id_soignant', read_only=True)
    poste_garde = serializers.PrimaryKeyRelatedField(source='id_poste_garde', read_only=True)
    soignant_nom = serializers.SerializerMethodField()
    poste_libelle = serializers.SerializerMethodField()
    type_garde_libelle = serializers.CharField(source='id_poste_garde.id_type_garde.libelle', read_only=True)
    unite_libelle = serializers.CharField(source='id_poste_garde.id_unite.libelle', read_only=True)
    service_libelle = serializers.CharField(source='id_poste_garde.id_unite.id_service.libelle', read_only=True)
    heure_debut = serializers.TimeField(source='id_poste_garde.heure_debut', read_only=True)
    heure_fin = serializers.TimeField(source='id_poste_garde.heure_fin', read_only=True)

    class Meta:
        model = AffectationGarde
        fields = ['id', 'soignant', 'soignant_nom', 'poste_garde', 'poste_libelle',
                  'type_garde_libelle', 'unite_libelle', 'service_libelle',
                  'heure_debut', 'heure_fin',
                  'date_garde', 'est_confirme']

    def get_soignant_nom(self, obj):
        return f"{obj.id_soignant.prenom} {obj.id_soignant.nom}"

    def get_poste_libelle(self, obj):
        pg = obj.id_poste_garde
        return f"{pg.id_unite.libelle} — {pg.id_type_garde.libelle} ({pg.heure_debut}–{pg.heure_fin})"


class AffectationGardeWriteSerializer(serializers.ModelSerializer):
    soignant = serializers.PrimaryKeyRelatedField(source='id_soignant', queryset=Soignant.objects.all())
    poste_garde = serializers.PrimaryKeyRelatedField(source='id_poste_garde', queryset=PosteGarde.objects.all())

    class Meta:
        model = AffectationGarde
        fields = ['soignant', 'poste_garde', 'date_garde', 'est_confirme']

    def validate(self, data):
        from .validators import valider_affectation
        soignant = data['id_soignant']
        poste = data['id_poste_garde']
        date = data['date_garde']
        exclude_id = self.instance.pk if self.instance else None
        valider_affectation(soignant, poste, date, exclude_id=exclude_id)
        return data
