from datetime import date, timedelta

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from AccountApp.models import Doctor, Patient
from .models import Appointment


class AppointmentModelsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.doctor = Doctor.objects.create_user(
            username="doctor1", password="DemoPass123!",
            license_number="ABC123", phone="22123456",
        )
        cls.other_doctor = Doctor.objects.create_user(
            username="doctor2", password="DemoPass123!",
            license_number="DEF456", phone="22123457",
        )
        cls.patient = Patient.objects.create_user(
            username="patient1", password="DemoPass123!",
            national_id="01234567", phone="55123456",
            birth_date=date(2000, 1, 1),
        )

    def appointment(self, **changes):
        values = {
            "doctor": self.doctor,
            "patient": self.patient,
            "reason": "Consultation",
            "appointment_date": timezone.now() + timedelta(days=2),
        }
        values.update(changes)
        return Appointment(**values)

    def test_defaults_and_optional_prescription(self):
        rdv = self.appointment()
        rdv.full_clean()
        rdv.save()
        self.assertEqual(rdv.status, Appointment.Status.PENDING)
        self.assertEqual(rdv.duration_minutes, 30)
        self.assertIsNotNone(rdv.created_at)
        self.assertIsNotNone(rdv.updated_at)

    def test_past_or_present_date_is_rejected_on_creation(self):
        for value in (timezone.now(), timezone.now() - timedelta(days=1)):
            with self.subTest(value=value):
                rdv = self.appointment(appointment_date=value)
                with self.assertRaises(ValidationError) as caught:
                    rdv.full_clean()
                self.assertIn("appointment_date", caught.exception.message_dict)

    def test_past_appointment_can_change_status_without_changing_date(self):
        # Représente un rendez-vous enregistré antérieurement puis devenu passé.
        rdv = self.appointment(appointment_date=timezone.now() - timedelta(days=1))
        rdv.save()
        rdv.status = Appointment.Status.CONFIRMED
        rdv.full_clean()
        rdv.save()
        rdv.refresh_from_db()
        self.assertEqual(rdv.status, Appointment.Status.CONFIRMED)

    def test_rescheduling_to_the_past_is_rejected(self):
        rdv = self.appointment()
        rdv.save()
        rdv.appointment_date = timezone.now() - timedelta(days=1)
        with self.assertRaises(ValidationError) as caught:
            rdv.full_clean()
        self.assertIn("appointment_date", caught.exception.message_dict)

    def test_same_doctor_and_instant_are_rejected_during_validation(self):
        existing = self.appointment()
        existing.save()
        duplicate = self.appointment(appointment_date=existing.appointment_date)
        with self.assertRaises(ValidationError):
            duplicate.full_clean()

    def test_database_rejects_duplicate_even_without_full_clean(self):
        existing = self.appointment()
        existing.save()
        duplicate = self.appointment(appointment_date=existing.appointment_date)
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                duplicate.save()

    def test_same_instant_is_allowed_for_a_different_doctor(self):
        existing = self.appointment()
        existing.save()
        rdv = self.appointment(
            doctor=self.other_doctor, appointment_date=existing.appointment_date
        )
        rdv.full_clean()
        rdv.save()

    def test_same_pair_can_have_several_appointments(self):
        later = self.appointment()
        later.save()
        earlier = self.appointment(
            appointment_date=later.appointment_date - timedelta(days=1)
        )
        earlier.full_clean()
        earlier.save()
        self.assertEqual(list(Appointment.objects.all()), [earlier, later])

    def test_pdf_extension_is_accepted(self):
        rdv = self.appointment(
            prescription=SimpleUploadedFile("ordonnance.pdf", b"%PDF-1.4\n")
        )
        rdv.full_clean()

    def test_other_file_extension_is_rejected(self):
        rdv = self.appointment(
            prescription=SimpleUploadedFile("ordonnance.txt", b"texte")
        )
        with self.assertRaises(ValidationError) as caught:
            rdv.full_clean()
        self.assertIn("prescription", caught.exception.message_dict)

    def test_invalid_status_is_rejected(self):
        rdv = self.appointment(status="UNKNOWN")
        with self.assertRaises(ValidationError) as caught:
            rdv.full_clean()
        self.assertIn("status", caught.exception.message_dict)

    def test_deleting_a_doctor_cascades_to_appointments(self):
        rdv = self.appointment()
        rdv.save()
        self.doctor.delete()
        self.assertFalse(Appointment.objects.filter(pk=rdv.pk).exists())
        self.assertTrue(Patient.objects.filter(pk=self.patient.pk).exists())

    def test_bad_date_format_gives_a_validation_error(self):
        rdv = self.appointment(appointment_date="date-invalide")
        with self.assertRaises(ValidationError) as caught:
            rdv.full_clean()
        self.assertIn("appointment_date", caught.exception.message_dict)

    def test_naive_datetime_is_interpreted_in_project_timezone(self):
        future = timezone.now() + timedelta(days=1)
        naive = timezone.make_naive(future, timezone.get_default_timezone())
        rdv = self.appointment(appointment_date=naive)
        rdv.full_clean()
        self.assertTrue(timezone.is_aware(rdv.appointment_date))
