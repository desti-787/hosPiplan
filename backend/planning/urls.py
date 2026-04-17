from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()

# Référentiels (lecture)
router.register(r'categories',    views.CategoriePersonnelViewSet, basename='categorie')
router.register(r'grades',        views.GradeViewSet,              basename='grade')
router.register(r'specialites',   views.SpecialiteViewSet,         basename='specialite')
router.register(r'services',      views.ServiceViewSet,            basename='service')
router.register(r'unites',        views.UniteSoinsViewSet,         basename='unite')
router.register(r'types-gardes',  views.TypeGardeViewSet,          basename='type-garde')
router.register(r'certifications',views.CertificationViewSet,      basename='certification')
router.register(r'types-contrats',views.TypeContratViewSet,        basename='type-contrat')
router.register(r'types-absences',views.TypeAbsenceViewSet,        basename='type-absence')

# CRUD métier
router.register(r'soignants',     views.SoignantViewSet,           basename='soignant')
router.register(r'postes',        views.PosteGardeViewSet,         basename='poste')
router.register(r'absences',      views.AbsenceViewSet,            basename='absence')
router.register(r'affectations',  views.AffectationGardeViewSet,   basename='affectation')

urlpatterns = [
    path('', include(router.urls)),
]
