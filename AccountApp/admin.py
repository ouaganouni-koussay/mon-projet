from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Doctor, Patient, Specialty, User


@admin.register(User)
class AccountAdmin(UserAdmin):
    list_display = ("username", "first_name", "last_name", "email", "is_staff")


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Doctor)
class DoctorAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Informations médicales", {"fields": ("license_number", "phone", "specialties")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Coordonnées", {"fields": ("first_name", "last_name", "email")}),
        ("Informations médicales", {"fields": ("license_number", "phone", "specialties")}),
    )
    list_display = ("username", "first_name", "last_name", "license_number", "phone")
    search_fields = ("username", "first_name", "last_name", "license_number")
    list_filter = ("specialties", "is_active")
    filter_horizontal = UserAdmin.filter_horizontal + ("specialties",)

    def get_readonly_fields(self, request, obj=None):
        return ("license_number",) if obj else ()


@admin.register(Patient)
class PatientAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Informations patient", {"fields": ("national_id", "phone", "birth_date")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Coordonnées", {"fields": ("first_name", "last_name", "email")}),
        ("Informations patient", {"fields": ("national_id", "phone", "birth_date")}),
    )
    list_display = ("username", "first_name", "last_name", "national_id", "phone", "birth_date")
    search_fields = ("username", "first_name", "last_name", "national_id")

    def get_readonly_fields(self, request, obj=None):
        return ("national_id",) if obj else ()
