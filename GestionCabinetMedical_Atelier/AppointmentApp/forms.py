from django import forms

from AccountApp.models import Doctor, Patient
from .models import Appointment


class AppointmentForm(forms.ModelForm):
    """Réservation : seuls médecin, date et motif peuvent être saisis."""

    class Meta:
        model = Appointment
        fields = ["doctor", "appointment_date", "reason"]
        labels = {"doctor": "Médecin", "patient": "Patient", "appointment_date": "Date et heure", "reason": "Motif", "status": "Statut"}
        widgets = {
            "appointment_date": forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"}),
            "reason": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "doctor" in self.fields:
            self.fields["doctor"].queryset = Doctor.objects.order_by("username")
        if "patient" in self.fields:
            self.fields["patient"].queryset = Patient.objects.order_by("username")

    def clean(self):
        cleaned = super().clean()
        # ModelForm ignore la contrainte multi-champs quand doctor est exclu
        # du formulaire patient. On contrôle donc explicitement ce créneau.
        doctor = cleaned.get("doctor") if "doctor" in self.fields else self.instance.doctor
        date = cleaned.get("appointment_date")
        if self.instance.pk and date:
            # Le widget permet de choisir la minute. Garder les secondes de
            # l'instant d'origine si cette minute n'a pas changé : un ancien
            # rendez-vous peut ainsi recevoir un nouveau motif sans être redaté.
            original = self.instance.appointment_date
            if date.replace(second=0, microsecond=0) == original.replace(second=0, microsecond=0):
                date = cleaned["appointment_date"] = original
        if doctor and date:
            occupied = Appointment.objects.filter(doctor=doctor, appointment_date=date)
            if self.instance.pk:
                occupied = occupied.exclude(pk=self.instance.pk)
            if occupied.exists():
                self.add_error("appointment_date", "Ce médecin a déjà un rendez-vous à cette date.")
        return cleaned


class AppointmentUpdateForm(AppointmentForm):
    class Meta(AppointmentForm.Meta):
        fields = ["appointment_date", "reason"]


class AppointmentOfficeForm(AppointmentForm):
    """Variante du CRUD général des captures du cours."""
    class Meta(AppointmentForm.Meta):
        fields = ["doctor", "patient", "appointment_date", "reason"]


class AppointmentOfficeUpdateForm(AppointmentForm):
    class Meta(AppointmentForm.Meta):
        fields = ["doctor", "patient", "appointment_date", "reason", "status"]
