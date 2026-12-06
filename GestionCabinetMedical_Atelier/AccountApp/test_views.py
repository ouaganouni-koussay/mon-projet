from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AppointmentApp.models import Appointment
from .models import Doctor, Patient, Specialty


class AccountViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.doctor = Doctor.objects.create_user(
            username="z_medecin", first_name="Ines", last_name="Mansour",
            license_number="MED001", phone="22123456",
        )
        cls.first_doctor = Doctor.objects.create_user(
            username="a_medecin", first_name="Amine", last_name="Ben Ali",
            license_number="MED002", phone="22123457",
        )
        specialty = Specialty.objects.create(name="Cardiologie")
        cls.doctor.specialties.add(specialty)
        cls.patient = Patient.objects.create_user(
            username="patient_vue", first_name="Sarra", last_name="Trabelsi",
            national_id="01234567", phone="55123456", birth_date=date(2000, 1, 1),
        )
        cls.appointment = Appointment.objects.create(
            doctor=cls.doctor, patient=cls.patient, reason="Contrôle annuel",
            appointment_date=timezone.now() + timedelta(days=3),
        )

    def test_home_links_to_front_office(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        for name in ("list_medecin", "list_patient", "list_rdv"):
            self.assertContains(response, reverse(name))

    def test_bonjour_uses_url_value_and_escapes_html(self):
        response = self.client.get(reverse("bonjour", args=["3A12"]))
        self.assertContains(response, "Bonjour 3A12")
        response = self.client.get(reverse("bonjour", args=["<b>3A12</b>".replace("/", "")]))
        self.assertNotContains(response, "<b>3A12")

    def test_both_doctor_lists_show_specialties_in_username_order(self):
        for name in ("list_medecin", "list_medecin_function"):
            with self.subTest(route=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, "Cardiologie")
                self.assertContains(response, "Ines")
                self.assertEqual(
                    list(response.context["doctors"]),
                    [self.first_doctor, self.doctor],
                )

    def test_doctor_detail_shows_specialty_and_appointment_patient(self):
        response = self.client.get(reverse("detail_medecin", args=[self.doctor.pk]))
        self.assertContains(response, "Cardiologie")
        self.assertContains(response, "Trabelsi")
        self.assertEqual(
            self.client.get(reverse("detail_medecin", args=[999999])).status_code,
            404,
        )

    def test_patient_list_links_to_patient_appointments(self):
        response = self.client.get(reverse("list_patient"))
        self.assertContains(response, "Trabelsi")
        self.assertContains(response, reverse("mes_rdv", args=[self.patient.pk]))

    def test_numeric_matricule_detail_preserves_leading_zero(self):
        self.doctor.license_number = "012345"
        self.doctor.save(update_fields=["license_number"])
        response = self.client.get(reverse("detail_medecin_matricule", args=["012345"]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "AccountApp/doctor_detail.html")
        self.assertEqual(response.context["doctor"], self.doctor)
        self.assertContains(response, "Cardiologie")
        self.assertContains(response, "Trabelsi")

    def test_matricule_regex_rejects_malformed_or_unknown_values(self):
        for value in ("12345", "1234567", "ABC123", "12345a", "١٢٣٤٥٦", "999999"):
            with self.subTest(matricule=value):
                self.assertEqual(self.client.get(f"/medecin/{value}/").status_code, 404)
        self.assertEqual(self.client.get("/medecin/123456/extra/").status_code, 404)

    def test_bonjour_workshop_class_example(self):
        self.assertContains(self.client.get("/bonjour/koussay3A12/"), "Bonjour koussay3A12")

    def test_empty_lists_render_successfully(self):
        Appointment.objects.all().delete()
        Doctor.objects.all().delete()
        Patient.objects.all().delete()
        for name in ("list_medecin", "list_medecin_function", "list_patient"):
            with self.subTest(route=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                context_key = "patients" if name == "list_patient" else "doctors"
                self.assertFalse(response.context[context_key])
