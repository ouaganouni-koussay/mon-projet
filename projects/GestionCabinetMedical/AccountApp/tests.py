from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone

from .models import Doctor, Patient, Specialty


class AccountModelsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.doctor = Doctor.objects.create_user(
            username="doctor1", password="DemoPass123!",
            first_name="Ahmed", last_name="Ali",
            license_number="ABC123", phone="22123456",
        )
        cls.patient = Patient.objects.create_user(
            username="patient1", password="DemoPass123!",
            national_id="01234567", phone="55123456",
            birth_date=date(2000, 1, 1),
        )

    def test_inheritance_and_hashed_password(self):
        parent = get_user_model().objects.get(pk=self.doctor.pk)
        self.assertEqual(parent.username, "doctor1")
        self.assertTrue(parent.check_password("DemoPass123!"))
        self.assertEqual(str(self.doctor), "Ahmed Ali")
        self.assertEqual(str(self.patient), "patient1")

    def test_doctor_has_several_specialties(self):
        cardio = Specialty.objects.create(name="Cardiologie")
        general = Specialty.objects.create(name="Médecine générale")
        self.doctor.specialties.add(cardio, general)
        self.assertSetEqual(
            set(self.doctor.specialties.values_list("name", flat=True)),
            {"Cardiologie", "Médecine générale"},
        )
        self.assertEqual(str(cardio), "Cardiologie")

    def test_phone_format_on_both_models(self):
        for person in (self.doctor, self.patient):
            for value in ("2212345", "221234567", "AB123456"):
                with self.subTest(model=type(person).__name__, value=value):
                    person.phone = value
                    with self.assertRaises(ValidationError) as caught:
                        person.full_clean()
                    self.assertIn("phone", caught.exception.message_dict)

    def test_license_requires_exactly_six_characters(self):
        for value in ("ABC", "ABC1234"):
            with self.subTest(value=value):
                self.doctor.license_number = value
                with self.assertRaises(ValidationError) as caught:
                    self.doctor.full_clean()
                self.assertIn("license_number", caught.exception.message_dict)

    def test_duplicate_license_is_rejected(self):
        other = Doctor(username="doctor2", license_number="ABC123", phone="22123456")
        other.set_unusable_password()
        with self.assertRaises(ValidationError) as caught:
            other.full_clean()
        self.assertIn("license_number", caught.exception.message_dict)

    def test_national_id_keeps_its_leading_zero(self):
        self.patient.full_clean()
        self.patient.refresh_from_db()
        self.assertEqual(self.patient.national_id, "01234567")

    def test_national_id_format_is_validated(self):
        for value in ("1234567", "123456789", "AB123456"):
            with self.subTest(value=value):
                self.patient.national_id = value
                with self.assertRaises(ValidationError) as caught:
                    self.patient.full_clean()
                self.assertIn("national_id", caught.exception.message_dict)

    def test_birth_date_must_be_strictly_past(self):
        for value in (timezone.localdate(), timezone.localdate() + timedelta(days=1)):
            with self.subTest(value=value):
                self.patient.birth_date = value
                with self.assertRaises(ValidationError) as caught:
                    self.patient.full_clean()
                self.assertIn("birth_date", caught.exception.message_dict)
