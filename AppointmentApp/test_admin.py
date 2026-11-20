from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient
from .models import Appointment


class AppointmentAdministrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_user = get_user_model().objects.create_superuser(
            username="admin_test", email="admin@example.test", password="Cabinet-Test-2026!"
        )
        cls.doctor = Doctor.objects.create_user(
            username="doctor_test", password="Cabinet-Test-2026!",
            license_number="DOC001", phone="22123456",
        )
        cls.patient = Patient.objects.create_user(
            username="patient_test", password="Cabinet-Test-2026!",
            national_id="01234567", phone="55123456", birth_date=date(2000, 1, 1),
        )

    def test_create_search_duplicate_and_delete_appointment_in_admin(self):
        self.client.force_login(self.admin_user)
        future = timezone.localtime(timezone.now() + timedelta(days=2))
        data = {
            "doctor": self.doctor.pk,
            "patient": self.patient.pk,
            "reason": "Consultation de contrôle",
            "appointment_date_0": future.strftime("%Y-%m-%d"),
            "appointment_date_1": future.strftime("%H:%M:%S"),
            "duration_minutes": 30,
            "status": Appointment.Status.PENDING,
            "_save": "Enregistrer",
        }
        url = reverse("admin:AppointmentApp_appointment_add")
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        appointment = Appointment.objects.get()
        response = self.client.get(
            reverse("admin:AppointmentApp_appointment_changelist"), {"q": "doctor_test"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["cl"].result_count, 1)
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["adminform"].form.errors)
        self.assertEqual(Appointment.objects.count(), 1)
        response = self.client.post(
            reverse("admin:AppointmentApp_appointment_delete", args=[appointment.pk]),
            {"post": "yes"},
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Appointment.objects.exists())
