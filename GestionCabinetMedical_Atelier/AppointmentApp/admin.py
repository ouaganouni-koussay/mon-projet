from datetime import timedelta

from django.contrib import admin, messages
from django.utils import timezone

from .models import Appointment


class DateRangeFilter(admin.SimpleListFilter):
    title = "date du rendez-vous"
    parameter_name = "date_range"

    def lookups(self, request, model_admin):
        return (
            ("today", "Aujourd'hui"),
            ("week", "Cette semaine"),
            ("upcoming", "À venir"),
        )

    def queryset(self, request, queryset):
        today = timezone.localdate()
        if self.value() == "today":
            return queryset.filter(appointment_date__date=today)
        if self.value() == "week":
            monday = today - timedelta(days=today.weekday())
            return queryset.filter(
                appointment_date__date__gte=monday,
                appointment_date__date__lt=monday + timedelta(days=7),
            )
        if self.value() == "upcoming":
            return queryset.filter(appointment_date__gte=timezone.now())
        return queryset


class AppointmentInline(admin.StackedInline):
    model = Appointment
    fk_name = "patient"
    extra = 0
    show_change_link = True
    autocomplete_fields = ("doctor",)
    readonly_fields = ("created_at", "updated_at")
    fields = (
        "doctor",
        ("appointment_date", "duration_minutes", "status"),
        "reason",
        "prescription",
        ("created_at", "updated_at"),
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "id", "appointment_date", "doctor", "patient",
        "duration_minutes", "status", "reason",
    )
    list_filter = ("status", "doctor", DateRangeFilter)
    list_editable = ("status",)
    search_fields = (
        "patient__last_name", "patient__national_id",
        "doctor__last_name", "doctor__license_number",
        "doctor__username", "duration_minutes",
    )
    ordering = ("-appointment_date",)
    list_per_page = 2
    autocomplete_fields = ("doctor", "patient")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Participants", {"fields": ("doctor", "patient")}),
        (
            "Planification",
            {"fields": ("appointment_date", "duration_minutes", "status")},
        ),
        ("Dossier", {"fields": ("reason", "prescription")}),
        ("Suivi", {"fields": ("created_at", "updated_at")}),
    )
    actions = ("confirm_appointments", "cancel_appointments")

    @admin.action(
        description="Confirmer les rendez-vous sélectionnés",
        permissions=("change",),
    )
    def confirm_appointments(self, request, queryset):
        count = queryset.update(status=Appointment.Status.CONFIRMED)
        self.message_user(
            request, f"{count} rendez-vous confirmé(s).", messages.SUCCESS
        )

    @admin.action(
        description="Annuler les rendez-vous sélectionnés",
        permissions=("change",),
    )
    def cancel_appointments(self, request, queryset):
        count = queryset.update(status=Appointment.Status.CANCELLED)
        self.message_user(
            request, f"{count} rendez-vous annulé(s).", messages.SUCCESS
        )
