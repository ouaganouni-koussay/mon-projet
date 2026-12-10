from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
from django.utils.html import format_html
from django.views.generic import ListView

from AppointmentApp.models import Appointment

from .models import Doctor, Patient, Specialty


def home(request):
    """Accueil du cabinet et accès aux exercices de l'atelier."""
    return render(request, "AccountApp/home.html", {
        "doctor_count": Doctor.objects.count(),
        "patient_count": Patient.objects.count(),
        "appointment_count": Appointment.objects.count(),
        "pending_count": Appointment.objects.filter(status=Appointment.Status.PENDING).count(),
        "upcoming_appointments": Appointment.objects.filter(
            appointment_date__gte=timezone.now(),
        ).select_related("doctor", "patient").order_by("appointment_date")[:5],
    })


def bonjour(request, classe):
    return HttpResponse(format_html("<h1>Bonjour {}</h1>", classe))


class ListMedecin(ListView):
    model = Doctor
    template_name = "AccountApp/doctor_list.html"
    context_object_name = "doctors"

    def get_queryset(self):
        return Doctor.objects.prefetch_related("specialties").order_by("username")


def list_medecin(request):
    doctors = Doctor.objects.prefetch_related("specialties").order_by("username")
    return render(request, "AccountApp/doctor_list.html", {"doctors": doctors})


def DetailMedecin(request, doctor_id):
    doctor = get_object_or_404(Doctor.objects.prefetch_related("specialties"), pk=doctor_id)
    return _render_doctor_detail(request, doctor)


def DetailMedecinMatricule(request, matricule):
    doctor = get_object_or_404(
        Doctor.objects.prefetch_related("specialties"), license_number=matricule,
    )
    return _render_doctor_detail(request, doctor)


def _render_doctor_detail(request, doctor):
    appointments = Appointment.objects.filter(doctor=doctor).select_related(
        "patient",
    ).order_by("appointment_date")
    return render(request, "AccountApp/doctor_detail.html", {
        "doctor": doctor,
        "appointments": appointments,
    })


class ListPatient(ListView):
    model = Patient
    template_name = "AccountApp/patient_list.html"
    context_object_name = "patients"
    ordering = ("username",)


class ListSpecialite(ListView):
    model = Specialty
    template_name = "AccountApp/specialty_list.html"
    context_object_name = "specialties"
    ordering = ("name",)
