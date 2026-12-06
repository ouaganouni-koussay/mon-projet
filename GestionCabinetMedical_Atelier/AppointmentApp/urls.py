from django.urls import path, re_path
from . import views

urlpatterns = [
    path("", views.ListRdv.as_view(), name="list_rdv"),
    path("fonction/", views.list_rendezvous, name="list_rdv_function"),
    path("ajouter/", views.RdvAdd.as_view(), name="rdv_add"),
    path("ajouter/fonction/", views.rdv_add_function, name="rdv_add_function"),
    path("detail/<int:pk>/", views.RdvDetail.as_view(), name="rdv_details"),
    re_path(r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$", views.rendezvous_par_statut, name="list_rdv_status"),
    path("<int:pk>/modifier/", views.RdvEdit.as_view(), name="rdv_edit"),
    path("<int:pk>/supprimer/", views.RdvDelete.as_view(), name="rdv_delete"),
    path("<int:patient_id>/", views.MesRdv, name="mes_rdv"),
    path("<int:patient_id>/nouveau/", views.PrendreRdv.as_view(), name="prendre_rdv"),
    path("<int:patient_id>/<int:rdv_id>/", views.DetailRdv, name="detail_rdv"),
    path("<int:patient_id>/<int:pk>/modifier/", views.UpdateRdv.as_view(), name="update_rdv"),
    path("<int:patient_id>/<int:pk>/annuler/", views.annuler_rdv, name="annuler_rdv"),
    path("<int:patient_id>/<int:pk>/supprimer/", views.DeleteRdv.as_view(), name="delete_rdv"),
]
