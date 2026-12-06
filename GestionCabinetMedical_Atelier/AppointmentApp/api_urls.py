from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAdminUser
from rest_framework.routers import APIRootView, DefaultRouter

from .api import AppointmentViewSet, DoctorViewSet, PatientViewSet, SpecialtyViewSet


class StaffAPIRootView(APIRootView):
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAdminUser,)


class StaffRouter(DefaultRouter):
    APIRootView = StaffAPIRootView


router = StaffRouter()
router.register("doctors", DoctorViewSet, basename="api-doctor")
router.register("patients", PatientViewSet, basename="api-patient")
router.register("specialties", SpecialtyViewSet, basename="api-specialty")
router.register("appointments", AppointmentViewSet, basename="api-appointment")

urlpatterns = router.urls
