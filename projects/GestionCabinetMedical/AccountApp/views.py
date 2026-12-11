from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.html import format_html
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from AppointmentApp.models import Appointment

from .forms import PatientSearchForm, SpecialtyForm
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

    def get_queryset(self):
        self.search_form = PatientSearchForm(self.request.GET or None)
        patients = super().get_queryset()
        if not self.search_form.is_valid():
            return patients.none()

        term = self.search_form.cleaned_data["term"]
        if term:
            patients = patients.filter(
                Q(username__icontains=term)
                | Q(first_name__icontains=term)
                | Q(last_name__icontains=term)
                | Q(national_id__icontains=term)
            )
        return patients

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["search_form"] = self.search_form
        return context


class ListSpecialite(ListView):
    model = Specialty
    template_name = "AccountApp/specialty_list.html"
    context_object_name = "specialties"
    ordering = ("name",)


class SpecialtyStaffPermissionMixin(LoginRequiredMixin, PermissionRequiredMixin):
    """Réserve les écritures aux membres de l'équipe ayant la permission Django."""

    def has_permission(self):
        return self.request.user.is_staff and super().has_permission()


class DetailSpecialite(DetailView):
    model = Specialty
    template_name = "AccountApp/specialty_detail.html"
    context_object_name = "specialty"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        doctors = self.object.doctor_set.order_by(
            "last_name", "first_name", "username",
        )
        context["doctors"] = doctors
        context["doctor_count"] = doctors.count()
        return context


class AjouterSpecialite(SpecialtyStaffPermissionMixin, CreateView):
    model = Specialty
    form_class = SpecialtyForm
    template_name = "AccountApp/specialty_form.html"
    permission_required = "AccountApp.add_specialty"
    success_url = reverse_lazy("list_specialite")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"La spécialité « {self.object.name} » a été ajoutée.",
        )
        return response


class ModifierSpecialite(SpecialtyStaffPermissionMixin, UpdateView):
    model = Specialty
    form_class = SpecialtyForm
    template_name = "AccountApp/specialty_form.html"
    context_object_name = "object"
    permission_required = "AccountApp.change_specialty"
    success_url = reverse_lazy("list_specialite")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"La spécialité « {self.object.name} » a été mise à jour.",
        )
        return response


class SupprimerSpecialite(SpecialtyStaffPermissionMixin, DeleteView):
    model = Specialty
    template_name = "AccountApp/specialty_confirm_delete.html"
    context_object_name = "specialty"
    permission_required = "AccountApp.delete_specialty"
    http_method_names = ["get", "post", "head", "options"]
    success_url = reverse_lazy("list_specialite")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["linked_doctor_count"] = self.object.doctor_set.count()
        return context

    def form_valid(self, form):
        specialty_name = self.object.name
        response = super().form_valid(form)
        messages.success(
            self.request,
            f"La spécialité « {specialty_name} » a été supprimée.",
        )
        return response
