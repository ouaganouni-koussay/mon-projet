from datetime import datetime, time, timedelta

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.db.models import IntegerField, OuterRef, Subquery, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone

from AppointmentApp.admin import AppointmentInline
from AppointmentApp.models import Appointment

from .forms import SpecialtyForm
from .models import Doctor, Patient, Specialty, User


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    form = SpecialtyForm
    list_display = ("id", "name", "created_at", "updated_at")
    search_fields = ("name",)
    readonly_fields = ("id", "created_at", "updated_at")
    ordering = ("name",)


class PersonAdmin(admin.ModelAdmin):
    """Les mots de passe se définissent depuis la fiche Utilisateur."""

    business_identifier = None

    def get_readonly_fields(self, request, obj=None):
        readonly = super().get_readonly_fields(request, obj)
        return (*readonly, self.business_identifier) if obj else readonly

    def save_model(self, request, obj, form, change):
        if not change:
            obj.set_unusable_password()
        super().save_model(request, obj, form, change)


@admin.register(Doctor)
class DoctorAdmin(PersonAdmin):
    business_identifier = "license_number"
    list_display = (
        "last_name", "first_name", "license_number", "phone",
        "confirmed_duration_today",
    )
    list_filter = ("specialties",)
    search_fields = ("license_number", "last_name", "first_name", "username")
    ordering = ("last_name",)
    filter_horizontal = ("specialties",)
    fieldsets = (
        ("Compte", {"fields": ("username", ("first_name", "last_name"), "email")}),
        ("Médecin", {"fields": ("license_number", "phone", "specialties")}),
    )

    def get_queryset(self, request):
        today = timezone.localdate()
        local_zone = timezone.get_current_timezone()
        start = timezone.make_aware(datetime.combine(today, time.min), local_zone)
        end = timezone.make_aware(
            datetime.combine(today + timedelta(days=1), time.min), local_zone,
        )
        # La sous-requête ne joint pas les spécialités : leurs filtres ne peuvent
        # donc ni multiplier les durées ni imposer une requête par médecin.
        totals = Appointment.objects.filter(
            doctor_id=OuterRef("pk"),
            status=Appointment.Status.CONFIRMED,
            appointment_date__gte=start,
            appointment_date__lt=end,
        ).order_by().values("doctor_id").annotate(
            minutes=Sum("duration_minutes"),
        ).values("minutes")
        return super().get_queryset(request).annotate(
            _confirmed_minutes_today=Coalesce(
                Subquery(totals, output_field=IntegerField()), Value(0),
            ),
        )

    @admin.display(
        description="Durée confirmée du jour (min)",
        ordering="_confirmed_minutes_today",
    )
    def confirmed_duration_today(self, doctor):
        return doctor._confirmed_minutes_today


@admin.register(Patient)
class PatientAdmin(PersonAdmin):
    business_identifier = "national_id"
    list_display = ("last_name", "first_name", "national_id", "phone", "birth_date")
    search_fields = ("last_name", "first_name", "national_id", "username")
    ordering = ("last_name",)
    inlines = (AppointmentInline,)
    fieldsets = (
        ("Compte", {"fields": ("username", ("first_name", "last_name"), "email")}),
        ("Patient", {"fields": ("national_id", "phone", "birth_date")}),
    )


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Informations personnelles",
            {"fields": ("first_name", "last_name", "email")},
        ),
    )
