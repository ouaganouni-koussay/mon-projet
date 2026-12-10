from django.urls import path, re_path

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("bonjour/<str:classe>/", views.bonjour, name="bonjour"),
    path("medecins/", views.ListMedecin.as_view(), name="list_medecin"),
    path("medecins/fonction/", views.list_medecin, name="list_medecin_function"),
    path("medecins/<int:doctor_id>/", views.DetailMedecin, name="detail_medecin"),
    re_path(
        r"^medecin/(?P<matricule>[0-9]{6})/$",
        views.DetailMedecinMatricule,
        name="detail_medecin_matricule",
    ),
    path("patients/", views.ListPatient.as_view(), name="list_patient"),
    path("specialites/", views.ListSpecialite.as_view(), name="list_specialite"),
    path(
        "specialites/ajouter/",
        views.AjouterSpecialite.as_view(),
        name="specialite_ajouter",
    ),
    path(
        "specialites/<int:pk>/",
        views.DetailSpecialite.as_view(),
        name="specialite_detail",
    ),
    path(
        "specialites/<int:pk>/modifier/",
        views.ModifierSpecialite.as_view(),
        name="specialite_modifier",
    ),
    path(
        "specialites/<int:pk>/supprimer/",
        views.SupprimerSpecialite.as_view(),
        name="specialite_supprimer",
    ),
]
