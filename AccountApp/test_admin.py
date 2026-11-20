from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Doctor, Patient, Specialty


class AdministrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_user = get_user_model().objects.create_superuser(
            username="admin_test", email="admin@example.test", password="Cabinet-Test-2026!"
        )
        cls.specialty = Specialty.objects.create(name="Cardiologie")
        cls.doctor = Doctor.objects.create_user(
            username="doctor_existing", password="Cabinet-Test-2026!",
            license_number="DOC001", phone="22123456",
        )
        cls.doctor.specialties.add(cls.specialty)
        cls.patient = Patient.objects.create_user(
            username="patient_existing", password="Cabinet-Test-2026!",
            national_id="01234567", phone="55123456", birth_date=date(2000, 1, 1),
        )

    def setUp(self):
        self.client.force_login(self.admin_user)

    def account_data(self, username):
        return {
            "username": username,
            "usable_password": "true",
            "password1": "Cabinet-Test-2026!",
            "password2": "Cabinet-Test-2026!",
            "first_name": "Compte",
            "last_name": "Test",
            "email": "compte@example.test",
            "_save": "Enregistrer",
        }

    def test_admin_creates_doctor_with_hashed_password_and_specialties(self):
        data = self.account_data("doctor_created")
        data.update(license_number="DOC002", phone="22123457", specialties=[self.specialty.pk])
        response = self.client.post(reverse("admin:AccountApp_doctor_add"), data)
        self.assertEqual(response.status_code, 302)
        doctor = Doctor.objects.get(username="doctor_created")
        self.assertTrue(doctor.check_password(data["password1"]))
        self.assertNotEqual(doctor.password, data["password1"])
        self.assertIn(self.specialty, doctor.specialties.all())

    def test_admin_creates_patient_with_leading_zero_in_cin(self):
        data = self.account_data("patient_created")
        data.update(national_id="00123456", phone="55123457", birth_date="2001-02-03")
        response = self.client.post(reverse("admin:AccountApp_patient_add"), data)
        self.assertEqual(response.status_code, 302)
        patient = Patient.objects.get(username="patient_created")
        self.assertEqual(patient.national_id, "00123456")
        self.assertTrue(patient.check_password(data["password1"]))

    def test_admin_refuses_invalid_patient_without_creating_parent_user(self):
        data = self.account_data("invalid_patient")
        data.update(national_id="ABC", phone="55123457", birth_date="2001-02-03")
        response = self.client.post(reverse("admin:AccountApp_patient_add"), data)
        self.assertEqual(response.status_code, 200)
        self.assertIn("national_id", response.context["adminform"].form.errors)
        self.assertFalse(get_user_model().objects.filter(username="invalid_patient").exists())

    def test_identifiers_remain_unchanged_when_posted_to_change_forms(self):
        for person, model_name, immutable, new_value in (
            (self.doctor, "doctor", "license_number", "HACK01"),
            (self.patient, "patient", "national_id", "98765432"),
        ):
            with self.subTest(model=model_name):
                original = getattr(person, immutable)
                joined = timezone.localtime(person.date_joined)
                data = {
                    "username": person.username,
                    "first_name": "Modifié",
                    "last_name": "Test",
                    "email": "compte@example.test",
                    "phone": person.phone,
                    "is_active": "on",
                    "date_joined_0": joined.strftime("%Y-%m-%d"),
                    "date_joined_1": joined.strftime("%H:%M:%S"),
                    immutable: new_value,
                    "_save": "Enregistrer",
                }
                if model_name == "doctor":
                    data["specialties"] = [self.specialty.pk]
                else:
                    data["birth_date"] = "2000-01-01"
                response = self.client.post(
                    reverse(f"admin:AccountApp_{model_name}_change", args=[person.pk]), data
                )
                self.assertEqual(response.status_code, 302)
                person.refresh_from_db()
                self.assertEqual(getattr(person, immutable), original)
                self.assertEqual(person.first_name, "Modifié")

    def test_homepage_is_public_but_management_requires_staff_login(self):
        self.client.logout()
        response = self.client.get(reverse("appointments:accueil"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cabinet")
        self.assertTemplateUsed(response, "AppointmentApp/accueil.html")
        for name in ("admin:index", "admin:AccountApp_doctor_changelist",
                     "admin:AccountApp_patient_changelist", "admin:AppointmentApp_appointment_changelist"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 302)
        self.client.force_login(self.doctor)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)
