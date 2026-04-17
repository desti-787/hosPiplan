from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q

from .models import (
    Soignant, Grade, CategoriePersonnel, Specialite,
    Service, UniteSoins, TypeGarde, PosteGarde,
    Certification, TypeContrat, TypeAbsence,
    Absence, AffectationGarde, PretInterService,
)
from .serializers import (
    SoignantListSerializer, SoignantDetailSerializer, SoignantWriteSerializer,
    PosteGardeSerializer, AbsenceSerializer,
    AffectationGardeReadSerializer, AffectationGardeWriteSerializer,
    GradeSerializer, CategoriePersonnelSerializer, SpecialiteSerializer,
    ServiceSerializer, UniteSoinsSerializer, TypeGardeSerializer,
    CertificationSerializer, TypeContratSerializer, TypeAbsenceSerializer,
)


# ── Référentiels (lecture seule pour le frontend) ────────────────────────────

class CategoriePersonnelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CategoriePersonnel.objects.all()
    serializer_class = CategoriePersonnelSerializer


class GradeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Grade.objects.select_related('id_categorie').all()
    serializer_class = GradeSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        categorie = self.request.query_params.get('categorie')
        if categorie:
            qs = qs.filter(id_categorie=categorie)
        return qs


class SpecialiteViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Specialite.objects.select_related('id_specialite_parent').all()
    serializer_class = SpecialiteSerializer


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer


class UniteSoinsViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = UniteSoins.objects.select_related('id_service').all()
    serializer_class = UniteSoinsSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        service = self.request.query_params.get('service')
        if service:
            qs = qs.filter(id_service=service)
        return qs


class TypeGardeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TypeGarde.objects.all()
    serializer_class = TypeGardeSerializer


class CertificationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Certification.objects.all()
    serializer_class = CertificationSerializer


class TypeContratViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TypeContrat.objects.all()
    serializer_class = TypeContratSerializer


class TypeAbsenceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TypeAbsence.objects.all()
    serializer_class = TypeAbsenceSerializer


# ── Soignants (CRUD complet) ──────────────────────────────────────────────────

class SoignantViewSet(viewsets.ModelViewSet):
    """
    CRUD complet sur les soignants.
    GET /soignants/          → liste
    GET /soignants/{id}/     → détail avec certifications et contrat actif
    POST /soignants/         → créer
    PATCH /soignants/{id}/   → modifier
    DELETE /soignants/{id}/  → supprimer (soft delete préférable)
    GET /soignants/{id}/absences/     → absences du soignant
    GET /soignants/{id}/affectations/ → affectations du soignant
    """
    def get_queryset(self):
        qs = Soignant.objects.select_related('id_grade__id_categorie')
        # Filtres optionnels
        actif = self.request.query_params.get('actif')
        grade = self.request.query_params.get('grade')
        service = self.request.query_params.get('service')
        search = self.request.query_params.get('search')

        if actif is not None:
            qs = qs.filter(est_actif=(actif.lower() == 'true'))
        if grade:
            qs = qs.filter(id_grade=grade)
        if service:
            qs = qs.filter(
                affectationservice__id_service=service,
                affectationservice__date_fin__isnull=True
            )
        if search:
            qs = qs.filter(
                Q(nom__icontains=search) | Q(prenom__icontains=search) | Q(matricule__icontains=search)
            )
        return qs

    def get_serializer_class(self):
        if self.action == 'list':
            return SoignantListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return SoignantWriteSerializer
        return SoignantDetailSerializer

    def destroy(self, request, *args, **kwargs):
        """Soft delete : désactiver plutôt que supprimer."""
        soignant = self.get_object()
        soignant.est_actif = False
        soignant.save()
        return Response(
            {'message': f"{soignant} a été désactivé(e)."},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['get'], url_path='absences')
    def absences(self, request, pk=None):
        soignant = self.get_object()
        qs = soignant.absence_set.select_related('id_type_absence').order_by('-date_debut')
        return Response(AbsenceSerializer(qs, many=True).data)

    @action(detail=True, methods=['get'], url_path='affectations')
    def affectations(self, request, pk=None):
        soignant = self.get_object()
        date_debut = request.query_params.get('date_debut')
        date_fin = request.query_params.get('date_fin')
        qs = soignant.affectationgarde_set.select_related(
            'id_poste_garde__id_type_garde', 'id_poste_garde__id_unite__id_service'
        ).order_by('date_garde')
        if date_debut:
            qs = qs.filter(date_garde__gte=date_debut)
        if date_fin:
            qs = qs.filter(date_garde__lte=date_fin)
        return Response(AffectationGardeReadSerializer(qs, many=True).data)


# ── Postes de garde (CRUD complet) ────────────────────────────────────────────

class PosteGardeViewSet(viewsets.ModelViewSet):
    """
    CRUD sur les postes de garde.
    Filtres GET : ?service=, ?unite=, ?type_garde=, ?actif=
    """
    serializer_class = PosteGardeSerializer

    def get_queryset(self):
        qs = PosteGarde.objects.select_related(
            'id_unite__id_service', 'id_type_garde'
        )
        service = self.request.query_params.get('service')
        unite = self.request.query_params.get('unite')
        type_garde = self.request.query_params.get('type_garde')
        actif = self.request.query_params.get('actif')

        if service:
            qs = qs.filter(id_unite__id_service=service)
        if unite:
            qs = qs.filter(id_unite=unite)
        if type_garde:
            qs = qs.filter(id_type_garde=type_garde)
        if actif is not None:
            qs = qs.filter(est_actif=(actif.lower() == 'true'))
        return qs


# ── Absences ──────────────────────────────────────────────────────────────────

class AbsenceViewSet(viewsets.ModelViewSet):
    """
    Déclarer / lister / modifier / supprimer des absences.
    Filtres : ?soignant=, ?date_debut=, ?date_fin=
    """
    serializer_class = AbsenceSerializer

    def get_queryset(self):
        qs = Absence.objects.select_related('id_soignant', 'id_type_absence').order_by('-date_debut')
        soignant = self.request.query_params.get('soignant')
        date_debut = self.request.query_params.get('date_debut')
        date_fin = self.request.query_params.get('date_fin')

        if soignant:
            qs = qs.filter(id_soignant=soignant)
        if date_debut:
            qs = qs.filter(date_fin_prevue__gte=date_debut)
        if date_fin:
            qs = qs.filter(date_debut__lte=date_fin)
        return qs


# ── Affectations de garde (CRUD + validation) ─────────────────────────────────

class AffectationGardeViewSet(viewsets.ModelViewSet):
    """
    Créer / lire / supprimer des affectations.
    La création passe par le moteur de validation complet.
    Filtres : ?soignant=, ?poste_garde=, ?date_debut=, ?date_fin=, ?service=
    """
    def get_queryset(self):
        qs = AffectationGarde.objects.select_related(
            'id_soignant__id_grade',
            'id_poste_garde__id_type_garde',
            'id_poste_garde__id_unite__id_service'
        ).order_by('date_garde', 'id_poste_garde__heure_debut')

        soignant = self.request.query_params.get('soignant')
        poste = self.request.query_params.get('poste_garde')
        date_debut = self.request.query_params.get('date_debut')
        date_fin = self.request.query_params.get('date_fin')
        service = self.request.query_params.get('service')

        if soignant:
            qs = qs.filter(id_soignant=soignant)
        if poste:
            qs = qs.filter(id_poste_garde=poste)
        if date_debut:
            qs = qs.filter(date_garde__gte=date_debut)
        if date_fin:
            qs = qs.filter(date_garde__lte=date_fin)
        if service:
            qs = qs.filter(id_poste_garde__id_unite__id_service=service)
        return qs

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return AffectationGardeWriteSerializer
        return AffectationGardeReadSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        affectation = serializer.save()
        read_serializer = AffectationGardeReadSerializer(affectation)
        return Response(read_serializer.data, status=status.HTTP_201_CREATED)
