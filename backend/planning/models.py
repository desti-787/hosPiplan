# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Absence(models.Model):
    id_absence = models.AutoField(primary_key=True)
    id_soignant = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='id_soignant')
    id_type_absence = models.ForeignKey('TypeAbsence', models.DO_NOTHING, db_column='id_type_absence')
    date_debut = models.DateField()
    date_fin_prevue = models.DateField()
    date_fin_reelle = models.DateField(blank=True, null=True)
    motif = models.TextField(blank=True, null=True)
    valide_par = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='valide_par', related_name='absence_valide_par_set', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'absence'


class AffectationGarde(models.Model):
    id_affectation_garde = models.AutoField(primary_key=True)
    id_soignant = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='id_soignant')
    id_poste_garde = models.ForeignKey('PosteGarde', models.DO_NOTHING, db_column='id_poste_garde')
    date_garde = models.DateField()
    heure_debut_reelle = models.TimeField(blank=True, null=True)
    heure_fin_reelle = models.TimeField(blank=True, null=True)
    est_confirme = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'affectation_garde'
        unique_together = (('id_soignant', 'id_poste_garde', 'date_garde'),)


class AffectationService(models.Model):
    id_affectation = models.AutoField(primary_key=True)
    id_soignant = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='id_soignant')
    id_service = models.ForeignKey('Service', models.DO_NOTHING, db_column='id_service')
    date_debut = models.DateField()
    date_fin = models.DateField(blank=True, null=True)
    est_principale = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'affectation_service'


class BesoinPersonnelPeriode(models.Model):
    id_besoin = models.AutoField(primary_key=True)
    id_poste_garde = models.ForeignKey('PosteGarde', models.DO_NOTHING, db_column='id_poste_garde')
    jour_semaine = models.SmallIntegerField(blank=True, null=True)
    mois_debut = models.SmallIntegerField(blank=True, null=True)
    mois_fin = models.SmallIntegerField(blank=True, null=True)
    nb_soignants_min = models.SmallIntegerField()
    nb_soignants_max = models.SmallIntegerField()
    motif = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'besoin_personnel_periode'


class CategoriePersonnel(models.Model):
    id_categorie = models.AutoField(primary_key=True)
    libelle = models.CharField(unique=True, max_length=100)
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'categorie_personnel'


class Certification(models.Model):
    id_certification = models.AutoField(primary_key=True)
    code = models.CharField(unique=True, max_length=50)
    libelle = models.CharField(max_length=200)
    duree_validite_mois = models.SmallIntegerField()
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'certification'


class CertificationSoignant(models.Model):
    id_cert_soignant = models.AutoField(primary_key=True)
    id_soignant = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='id_soignant')
    id_certification = models.ForeignKey(Certification, models.DO_NOTHING, db_column='id_certification')
    date_obtention = models.DateField()
    date_expiration = models.DateField()
    organisme = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'certification_soignant'


class ChargePatiente(models.Model):
    id_charge_patiente = models.AutoField(primary_key=True)
    id_unite = models.ForeignKey('UniteSoins', models.DO_NOTHING, db_column='id_unite')
    date_mesure = models.DateField()
    nb_patients = models.SmallIntegerField()
    saisie_par = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='saisie_par', blank=True, null=True)
    est_suractivite = models.BooleanField()
    taux_occupation = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'charge_patiente'
        unique_together = (('id_unite', 'date_mesure'),)


class ContrainteSoignant(models.Model):
    id_contrainte = models.AutoField(primary_key=True)
    id_soignant = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='id_soignant')
    type_contrainte = models.CharField(max_length=20)
    description = models.TextField()
    jour_semaine = models.SmallIntegerField(blank=True, null=True)
    id_type_garde = models.ForeignKey('TypeGarde', models.DO_NOTHING, db_column='id_type_garde', blank=True, null=True)
    est_exclusion = models.BooleanField()
    date_debut_validite = models.DateField()
    date_fin_validite = models.DateField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'contrainte_soignant'


class Contrat(models.Model):
    id_contrat = models.AutoField(primary_key=True)
    id_soignant = models.OneToOneField('Soignant', models.DO_NOTHING, db_column='id_soignant')
    id_type_contrat = models.ForeignKey('TypeContrat', models.DO_NOTHING, db_column='id_type_contrat')
    date_debut = models.DateField()
    date_fin = models.DateField(blank=True, null=True)
    pourcentage_temps = models.DecimalField(max_digits=5, decimal_places=2)
    est_actif = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'contrat'


class EtatService(models.Model):
    id_etat_service = models.AutoField(primary_key=True)
    id_service = models.ForeignKey('Service', models.DO_NOTHING, db_column='id_service')
    type_etat = models.CharField(max_length=50)
    date_debut = models.DateField()
    date_fin = models.DateField(blank=True, null=True)
    motif = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'etat_service'


class Grade(models.Model):
    id_grade = models.AutoField(primary_key=True)
    libelle = models.CharField(unique=True, max_length=100)
    id_categorie = models.ForeignKey(CategoriePersonnel, models.DO_NOTHING, db_column='id_categorie')
    niveau = models.SmallIntegerField()
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'grade'


class PosteGarde(models.Model):
    id_poste_garde = models.AutoField(primary_key=True)
    id_unite = models.ForeignKey('UniteSoins', models.DO_NOTHING, db_column='id_unite')
    id_type_garde = models.ForeignKey('TypeGarde', models.DO_NOTHING, db_column='id_type_garde')
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    nb_soignants_min = models.SmallIntegerField()
    nb_soignants_max = models.SmallIntegerField()
    est_actif = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'poste_garde'


class PosteGardeCertification(models.Model):
    pk = models.CompositePrimaryKey('id_poste_garde', 'id_certification')
    id_poste_garde = models.ForeignKey(PosteGarde, models.DO_NOTHING, db_column='id_poste_garde')
    id_certification = models.ForeignKey(Certification, models.DO_NOTHING, db_column='id_certification')

    class Meta:
        managed = False
        db_table = 'poste_garde_certification'


class PrerequisCertification(models.Model):
    pk = models.CompositePrimaryKey('id_certification', 'id_prerequis')
    id_certification = models.ForeignKey(Certification, models.DO_NOTHING, db_column='id_certification')
    id_prerequis = models.ForeignKey(Certification, models.DO_NOTHING, db_column='id_prerequis', related_name='prerequiscertification_id_prerequis_set')

    class Meta:
        managed = False
        db_table = 'prerequis_certification'


class PretInterService(models.Model):
    id_pret = models.AutoField(primary_key=True)
    id_soignant = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='id_soignant')
    id_service_origine = models.ForeignKey('Service', models.DO_NOTHING, db_column='id_service_origine')
    id_service_accueil = models.ForeignKey('Service', models.DO_NOTHING, db_column='id_service_accueil', related_name='pretinterservice_id_service_accueil_set')
    date_debut = models.DateField()
    date_fin = models.DateField()
    motif = models.TextField(blank=True, null=True)
    valide_par = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='valide_par', related_name='pretinterservice_valide_par_set', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'pret_inter_service'


class RegleLegale(models.Model):
    id_regle = models.AutoField(primary_key=True)
    id_type_regle = models.ForeignKey('TypeRegle', models.DO_NOTHING, db_column='id_type_regle')
    valeur_numerique = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    valeur_texte = models.CharField(max_length=500, blank=True, null=True)
    unite_mesure = models.CharField(max_length=50, blank=True, null=True)
    date_application = models.DateField()
    date_fin = models.DateField(blank=True, null=True)
    source_legale = models.CharField(max_length=300, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'regle_legale'


class Service(models.Model):
    id_service = models.AutoField(primary_key=True)
    code = models.CharField(unique=True, max_length=20)
    libelle = models.CharField(max_length=150)
    niveau_criticite = models.SmallIntegerField()
    capacite_lits = models.SmallIntegerField()
    id_responsable = models.ForeignKey('Soignant', models.DO_NOTHING, db_column='id_responsable', blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'service'


class Soignant(models.Model):
    id_soignant = models.AutoField(primary_key=True)
    matricule = models.CharField(unique=True, max_length=20)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    id_grade = models.ForeignKey(Grade, models.DO_NOTHING, db_column='id_grade')
    email = models.CharField(unique=True, max_length=200)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    adresse = models.TextField(blank=True, null=True)
    est_actif = models.BooleanField()
    date_embauche = models.DateField()

    class Meta:
        managed = False
        db_table = 'soignant'


class Specialite(models.Model):
    id_specialite = models.AutoField(primary_key=True)
    libelle = models.CharField(unique=True, max_length=150)
    id_specialite_parent = models.ForeignKey('self', models.DO_NOTHING, db_column='id_specialite_parent', blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'specialite'


class SpecialiteSoignant(models.Model):
    pk = models.CompositePrimaryKey('id_soignant', 'id_specialite')
    id_soignant = models.ForeignKey(Soignant, models.DO_NOTHING, db_column='id_soignant')
    id_specialite = models.ForeignKey(Specialite, models.DO_NOTHING, db_column='id_specialite')
    date_obtention = models.DateField()

    class Meta:
        managed = False
        db_table = 'specialite_soignant'


class TypeAbsence(models.Model):
    id_type_absence = models.AutoField(primary_key=True)
    libelle = models.CharField(unique=True, max_length=100)
    est_planifiee = models.BooleanField()
    impact_quota_gardes = models.BooleanField()
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'type_absence'


class TypeContrat(models.Model):
    id_type_contrat = models.AutoField(primary_key=True)
    libelle = models.CharField(unique=True, max_length=100)
    heures_hebdo_max = models.DecimalField(max_digits=5, decimal_places=2)
    droit_conges = models.BooleanField()
    eligible_garde_nuit = models.BooleanField()
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'type_contrat'


class TypeGarde(models.Model):
    id_type_garde = models.AutoField(primary_key=True)
    libelle = models.CharField(unique=True, max_length=100)
    duree_heures = models.DecimalField(max_digits=4, decimal_places=2)
    majoration_salaire_pct = models.DecimalField(max_digits=5, decimal_places=2)
    repos_suivant_heures = models.DecimalField(max_digits=4, decimal_places=2)
    est_garde_nuit = models.BooleanField()
    est_week_end = models.BooleanField()
    est_astreinte = models.BooleanField()
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'type_garde'


class TypeRegle(models.Model):
    id_type_regle = models.AutoField(primary_key=True)
    code = models.CharField(unique=True, max_length=50)
    libelle = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'type_regle'


class UniteSoins(models.Model):
    id_unite = models.AutoField(primary_key=True)
    code = models.CharField(unique=True, max_length=20)
    libelle = models.CharField(max_length=150)
    id_service = models.ForeignKey(Service, models.DO_NOTHING, db_column='id_service')
    capacite_lits = models.SmallIntegerField()
    description = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'unite_soins'
