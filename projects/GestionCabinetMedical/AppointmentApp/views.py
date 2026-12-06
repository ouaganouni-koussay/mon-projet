from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from AccountApp.models import Patient
from .forms import AppointmentForm, AppointmentOfficeForm, AppointmentOfficeUpdateForm, AppointmentUpdateForm
from .models import Appointment


def appointment_queryset():
    return Appointment.objects.select_related("doctor", "patient")


class ListRdv(ListView):
    model = Appointment
    template_name = "AppointmentApp/appointment_list.html"
    context_object_name = "appointments"

    def get_queryset(self):
        return appointment_queryset().order_by("appointment_date")


def list_rendezvous(request):
    """Version fonctionnelle à comparer avec ListView."""
    return render(request, "AppointmentApp/appointment_list.html", {"appointments": appointment_queryset()})


def rendezvous_par_statut(request, status):
    statuses = {"en-attente": Appointment.Status.PENDING, "confirme": Appointment.Status.CONFIRMED, "annule": Appointment.Status.CANCELLED}
    choice = statuses[status]
    return render(request, "AppointmentApp/appointment_list.html", {
        "appointments": appointment_queryset().filter(status=choice), "status_label": choice.label,
    })


def MesRdv(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    return render(request, "AppointmentApp/patient_appointments.html", {
        "patient": patient, "appointments": appointment_queryset().filter(patient=patient).order_by("appointment_date"),
    })


def DetailRdv(request, patient_id, rdv_id):
    rdv = get_object_or_404(appointment_queryset(), pk=rdv_id, patient_id=patient_id)
    return render(request, "AppointmentApp/appointment_detail.html", {"rdv": rdv, "patient": rdv.patient})


class RdvDetail(DetailView):
    model = Appointment
    template_name = "AppointmentApp/appointment_detail.html"
    context_object_name = "rdv"

    def get_queryset(self):
        return appointment_queryset()


class SaveAppointmentMixin:
    template_name = "AppointmentApp/appointment_form.html"

    def form_valid(self, form):
        try:
            # La contrainte en base couvre aussi les réservations concurrentes.
            with transaction.atomic():
                response = super().form_valid(form)
        except IntegrityError:
            form.add_error(None, "Ce créneau vient d'être réservé. Choisissez une autre date.")
            return self.form_invalid(form)
        messages.success(self.request, "Le rendez-vous a été enregistré.")
        return response


class PatientContextMixin:
    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs["patient_id"])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["patient"] = self.patient
        return context

    def get_success_url(self):
        return reverse("mes_rdv", kwargs={"patient_id": self.patient.pk})


class PrendreRdv(PatientContextMixin, SaveAppointmentMixin, CreateView):
    model = Appointment
    form_class = AppointmentForm

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["instance"] = Appointment(patient=self.patient)
        return kwargs

    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)


class UpdateRdv(PatientContextMixin, SaveAppointmentMixin, UpdateView):
    model = Appointment
    form_class = AppointmentUpdateForm

    def get_queryset(self):
        return appointment_queryset().filter(patient=self.patient, status=Appointment.Status.PENDING)


@require_POST
def annuler_rdv(request, patient_id, pk):
    rdv = get_object_or_404(Appointment, pk=pk, patient_id=patient_id)
    if rdv.status != Appointment.Status.CANCELLED:
        rdv.status = Appointment.Status.CANCELLED
        rdv.save(update_fields=["status", "updated_at"])
        messages.success(request, "Le rendez-vous a été annulé.")
    return redirect("mes_rdv", patient_id=patient_id)


class DeleteRdv(PatientContextMixin, DeleteView):
    model = Appointment
    template_name = "AppointmentApp/appointment_confirm_delete.html"
    context_object_name = "rdv"
    success_url = reverse_lazy("list_patient")

    def get_queryset(self):
        return appointment_queryset().filter(patient=self.patient)

    def get_success_url(self):
        return str(self.success_url)


class RdvAdd(SaveAppointmentMixin, CreateView):
    model = Appointment
    form_class = AppointmentOfficeForm
    success_url = reverse_lazy("list_rdv")


class RdvEdit(SaveAppointmentMixin, UpdateView):
    model = Appointment
    form_class = AppointmentOfficeUpdateForm
    success_url = reverse_lazy("list_rdv")


class RdvDelete(DeleteView):
    model = Appointment
    template_name = "AppointmentApp/appointment_confirm_delete.html"
    context_object_name = "rdv"
    success_url = reverse_lazy("list_rdv")


def rdv_add_function(request):
    """Défi du cours : la même création avec fonction et ModelForm."""
    form = AppointmentOfficeForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error(None, "Ce créneau vient d'être réservé. Choisissez une autre date.")
        else:
            messages.success(request, "Le rendez-vous a été enregistré.")
            return redirect("list_rdv")
    return render(request, "AppointmentApp/appointment_form.html", {"form": form})
