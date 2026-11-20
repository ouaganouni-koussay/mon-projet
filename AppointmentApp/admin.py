from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("doctor", "patient", "appointment_date", "duration_minutes", "status")
    list_filter = ("status", "appointment_date")
    search_fields = (
        "doctor__username", "doctor__first_name", "doctor__last_name",
        "patient__username", "patient__first_name", "patient__last_name", "reason",
    )
    autocomplete_fields = ("doctor", "patient")
    date_hierarchy = "appointment_date"
    readonly_fields = ("created_at", "updated_at")
