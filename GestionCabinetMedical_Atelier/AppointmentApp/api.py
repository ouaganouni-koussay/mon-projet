"""API REST de l'atelier : comptes en lecture seule et CRUD des rendez-vous."""

from copy import copy

from django.core.exceptions import NON_FIELD_ERRORS, ValidationError as ModelValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import DjangoModelPermissions, IsAdminUser

from AccountApp.models import Doctor, Patient, Specialty
from .models import Appointment


class ModelPermissionsWithView(DjangoModelPermissions):
    """DjangoModelPermissions n'exige pas view_* par défaut sur GET."""

    perms_map = {
        **DjangoModelPermissions.perms_map,
        "GET": ["%(app_label)s.view_%(model_name)s"],
        "HEAD": ["%(app_label)s.view_%(model_name)s"],
    }


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ("id", "name")
        read_only_fields = fields


class DoctorSerializer(serializers.ModelSerializer):
    specialties = SpecialtySerializer(many=True, read_only=True)

    class Meta:
        model = Doctor
        fields = ("id", "username", "first_name", "last_name", "specialties")
        read_only_fields = fields


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ("id", "username", "first_name", "last_name")
        read_only_fields = fields


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = (
            "id", "doctor", "patient", "reason", "appointment_date",
            "duration_minutes", "status", "prescription", "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate(self, attrs):
        # DRF ne déclenche pas Model.full_clean() automatiquement. Une copie
        # conserve l'état persisté et permet de valider aussi un PATCH partiel.
        candidate = copy(self.instance) if self.instance is not None else Appointment()
        for field, value in attrs.items():
            setattr(candidate, field, value)
        try:
            candidate.full_clean()
        except ModelValidationError as error:
            details = error.message_dict if hasattr(error, "message_dict") else {
                NON_FIELD_ERRORS: error.messages,
            }
            raise serializers.ValidationError({
                "non_field_errors" if field == NON_FIELD_ERRORS else field: messages
                for field, messages in details.items()
            }) from error
        return attrs

    def create(self, validated_data):
        try:
            with transaction.atomic():
                return super().create(validated_data)
        except IntegrityError as error:
            # Le garde-fou SQL protège également deux créations simultanées.
            raise serializers.ValidationError({
                "non_field_errors": ["Ce médecin possède déjà un rendez-vous à cet instant."],
            }) from error

    def update(self, instance, validated_data):
        try:
            with transaction.atomic():
                return super().update(instance, validated_data)
        except IntegrityError as error:
            raise serializers.ValidationError({
                "non_field_errors": ["Ce médecin possède déjà un rendez-vous à cet instant."],
            }) from error


class StaffAPI:
    authentication_classes = (SessionAuthentication,)
    permission_classes = (IsAdminUser, ModelPermissionsWithView)
    pagination_class = None


class DoctorViewSet(StaffAPI, viewsets.ReadOnlyModelViewSet):
    queryset = Doctor.objects.prefetch_related("specialties").order_by("username")
    serializer_class = DoctorSerializer


class PatientViewSet(StaffAPI, viewsets.ReadOnlyModelViewSet):
    queryset = Patient.objects.order_by("username")
    serializer_class = PatientSerializer


class SpecialtyViewSet(StaffAPI, viewsets.ReadOnlyModelViewSet):
    queryset = Specialty.objects.order_by("name")
    serializer_class = SpecialtySerializer


class AppointmentViewSet(StaffAPI, viewsets.ModelViewSet):
    queryset = Appointment.objects.select_related("doctor", "patient").all()
    serializer_class = AppointmentSerializer
