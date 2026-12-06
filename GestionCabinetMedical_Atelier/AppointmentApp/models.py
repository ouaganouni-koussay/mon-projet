from datetime import datetime

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        CONFIRMED = "CONFIRMED", "Confirmé"
        CANCELLED = "CANCELLED", "Annulé"

    doctor = models.ForeignKey("AccountApp.Doctor", on_delete=models.CASCADE)
    patient = models.ForeignKey("AccountApp.Patient", on_delete=models.CASCADE)
    reason = models.TextField()
    appointment_date = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(
        max_length=9,
        choices=Status.choices,
        default=Status.PENDING,
    )
    prescription = models.FileField(
        upload_to="prescriptions/",
        blank=True,
        validators=[FileExtensionValidator(["pdf"])],
    )

    def __str__(self):
        return f"{self.patient} - {self.doctor} - {self.appointment_date:%d/%m/%Y %H:%M}"

    def get_absolute_url(self):
        return reverse("rdv_details", kwargs={"pk": self.pk})

    def clean(self):
        super().clean()

        # Les erreurs de format sont déjà traitées par clean_fields().
        if not isinstance(self.appointment_date, datetime):
            return

        if settings.USE_TZ and timezone.is_naive(self.appointment_date):
            self.appointment_date = timezone.make_aware(
                self.appointment_date, timezone.get_default_timezone()
            )

        date_changed = True
        if not self._state.adding:
            old_date = Appointment.objects.filter(pk=self.pk).values_list(
                "appointment_date", flat=True
            ).first()
            date_changed = old_date != self.appointment_date

        if date_changed and self.appointment_date <= timezone.now():
            raise ValidationError(
                {"appointment_date": "Le rendez-vous doit être futur."}
            )

    class Meta:
        ordering = ["appointment_date"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "appointment_date"],
                name="unique_doctor_appointment_date",
            )
        ]
