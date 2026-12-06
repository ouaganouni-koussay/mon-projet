from datetime import date, datetime, time, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone

from AppointmentApp.models import Appointment

from .models import Doctor, Patient, Specialty


class AccountAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(
            username="admin", password="AtelierAdmin938!"
        )
        cls.specialty = Specialty.objects.create(name="Cardiologie")
        cls.doctor = Doctor.objects.create_user(
            username="medecin", password="Medecin938!",
            first_name="Ines", last_name="Ben Ali",
            license_number="MED001", phone="22123456",
        )
        cls.doctor.specialties.add(cls.specialty)
        cls.patient = Patient.objects.create_user(
            username="patient", password="Patient938!",
            first_name="Amine", last_name="Mansour",
            national_id="01234567", phone="55123456",
            birth_date=date(2000, 1, 1),
        )

    def setUp(self):
        self.client.force_login(self.admin)

    @staticmethod
    def inline_management():
        return {
            "appointment_set-TOTAL_FORMS": "0",
            "appointment_set-INITIAL_FORMS": "0",
            "appointment_set-MIN_NUM_FORMS": "0",
            "appointment_set-MAX_NUM_FORMS": "1000",
        }

    def test_all_account_forms_render(self):
        for model_name in ("user", "specialty", "doctor", "patient"):
            with self.subTest(model=model_name):
                response = self.client.get(reverse(f"admin:AccountApp_{model_name}_add"))
                self.assertEqual(response.status_code, 200)
        for model_name, obj in (("doctor", self.doctor), ("patient", self.patient)):
            with self.subTest(model=model_name):
                response = self.client.get(
                    reverse(f"admin:AccountApp_{model_name}_change", args=(obj.pk,))
                )
                self.assertEqual(response.status_code, 200)

    def test_specialty_can_be_added_and_searched(self):
        response = self.client.post(
            reverse("admin:AccountApp_specialty_add"), {"name": "Pédiatrie", "_save": "1"}
        )
        self.assertEqual(response.status_code, 302)
        response = self.client.get(
            reverse("admin:AccountApp_specialty_changelist"), {"q": "Pédiatrie"}
        )
        self.assertEqual(
            list(response.context["cl"].queryset.values_list("name", flat=True)),
            ["Pédiatrie"],
        )

    def test_doctor_creation_uses_unusable_password_then_user_admin_hashes_it(self):
        response = self.client.post(reverse("admin:AccountApp_doctor_add"), {
            "username": "nouveau_medecin", "first_name": "Lina", "last_name": "Salah",
            "email": "lina@example.test", "license_number": "MED002",
            "phone": "22123457", "specialties": [self.specialty.pk],
            "password": "NePasStockerEnClair!", "_save": "1",
        })
        self.assertEqual(response.status_code, 302)
        doctor = Doctor.objects.get(username="nouveau_medecin")
        self.assertFalse(doctor.has_usable_password())
        self.assertEqual(doctor.specialties.get(), self.specialty)

        password = "Rivage!6742Cobalt"
        response = self.client.post(
            reverse("admin:auth_user_password_change", args=(doctor.pk,)),
            {"password1": password, "password2": password, "_save": "1"},
        )
        self.assertEqual(response.status_code, 302)
        doctor.refresh_from_db()
        self.assertNotEqual(doctor.password, password)
        self.assertTrue(doctor.check_password(password))

    def test_patient_creation_uses_model_validation_and_unusable_password(self):
        data = {
            "username": "nouveau_patient", "first_name": "Sami", "last_name": "Salem",
            "email": "sami@example.test", "national_id": "12345678",
            "phone": "55123457", "birth_date": "2001-02-03", "_save": "1",
            **self.inline_management(),
        }
        invalid = self.client.post(
            reverse("admin:AccountApp_patient_add"), {**data, "national_id": "INVALIDE"}
        )
        self.assertEqual(invalid.status_code, 200)
        self.assertIn("national_id", invalid.context["adminform"].form.errors)
        self.assertFalse(Patient.objects.filter(username="nouveau_patient").exists())

        response = self.client.post(reverse("admin:AccountApp_patient_add"), data)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Patient.objects.get(username="nouveau_patient").has_usable_password())

    def test_person_edits_preserve_passwords_and_business_identifiers(self):
        for model_name, person, extra in (
            ("doctor", self.doctor, {"license_number": "HACKED", "specialties": [self.specialty.pk]}),
            ("patient", self.patient, {
                "national_id": "99999999", "birth_date": "2000-01-01",
                **self.inline_management(),
            }),
        ):
            with self.subTest(model=model_name):
                original_password = person.password
                response = self.client.post(
                    reverse(f"admin:AccountApp_{model_name}_change", args=(person.pk,)),
                    {
                        "username": person.username, "first_name": person.first_name,
                        "last_name": person.last_name, "email": "miseajour@example.test",
                        "phone": "22112233", "password": "TexteEnClair!", "_save": "1",
                        **extra,
                    },
                )
                self.assertEqual(response.status_code, 302)
                person.refresh_from_db()
                self.assertEqual(person.password, original_password)
                self.assertEqual(person.phone, "22112233")
        self.assertEqual(self.doctor.license_number, "MED001")
        self.assertEqual(self.patient.national_id, "01234567")

    def test_patient_page_contains_appointment_history(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor, patient=self.patient, reason="Contrôle annuel",
            appointment_date=timezone.now() + timedelta(days=3),
        )
        response = self.client.get(
            reverse("admin:AccountApp_patient_change", args=(self.patient.pk,))
        )
        self.assertContains(response, "Contrôle annuel")
        formset = response.context["inline_admin_formsets"][0].formset
        self.assertEqual(list(formset.queryset), [appointment])

    def test_user_admin_creation_hashes_password_and_keeps_personal_fields(self):
        password = "Nuage!5728Tulipe"
        response = self.client.post(reverse("admin:AccountApp_user_add"), {
            "username": "compte_atelier", "password1": password, "password2": password,
            "usable_password": "true", "first_name": "Nour", "last_name": "Karim",
            "email": "nour@example.test", "_save": "1",
        })
        self.assertEqual(response.status_code, 302)
        user = get_user_model().objects.get(username="compte_atelier")
        self.assertTrue(user.check_password(password))
        self.assertNotEqual(user.password, password)
        self.assertEqual((user.first_name, user.last_name, user.email), (
            "Nour", "Karim", "nour@example.test",
        ))

    def test_doctor_daily_confirmed_duration_is_zero_without_appointments(self):
        model_admin = admin.site._registry[Doctor]
        request = RequestFactory().get(reverse("admin:AccountApp_doctor_changelist"))
        request.user = self.admin
        with self.assertNumQueries(1):
            doctors = list(model_admin.get_queryset(request))
        with self.assertNumQueries(0):
            self.assertEqual([model_admin.confirmed_duration_today(doctor) for doctor in doctors], [0])
        response = self.client.get(reverse("admin:AccountApp_doctor_changelist"))
        self.assertContains(response, "Durée confirmée du jour (min)")

    def test_doctor_daily_duration_respects_local_day_status_and_specialty_joins(self):
        today = date(2026, 12, 6)
        other_doctor = Doctor.objects.create_user(
            username="autre_medecin_duree", license_number="MED002", phone="22123457",
        )
        second_specialty = Specialty.objects.create(name="Médecine générale")
        self.doctor.specialties.add(second_specialty)
        model_admin = admin.site._registry[Doctor]
        request = RequestFactory().get(reverse("admin:AccountApp_doctor_changelist"))
        request.user = self.admin

        # Auckland a déjà changé de date tandis que l'UTC est encore la veille.
        with timezone.override(ZoneInfo("Pacific/Auckland")), patch(
            "AccountApp.admin.timezone.localdate", return_value=today,
        ):
            def appointment(day, hour, minute, duration, status=Appointment.Status.CONFIRMED, doctor=None):
                return Appointment.objects.create(
                    doctor=doctor or self.doctor, patient=self.patient, reason="Test durée quotidienne",
                    appointment_date=timezone.make_aware(datetime.combine(day, time(hour, minute))),
                    duration_minutes=duration, status=status,
                )

            appointment(today - timedelta(days=1), 23, 59, 300)
            appointment(today, 0, 0, 30)
            appointment(today, 23, 59, 30)
            appointment(today + timedelta(days=1), 0, 0, 400)
            appointment(today, 10, 0, 60, Appointment.Status.PENDING)
            appointment(today, 11, 0, 70, Appointment.Status.CANCELLED)
            appointment(today, 12, 0, 90, doctor=other_doctor)

            with self.assertNumQueries(1):
                doctors = list(model_admin.get_queryset(request).order_by("pk"))
            with self.assertNumQueries(0):
                self.assertEqual(
                    {doctor.pk: model_admin.confirmed_duration_today(doctor) for doctor in doctors},
                    {self.doctor.pk: 60, other_doctor.pk: 90},
                )
            # Les deux spécialités multiplieraient un SUM fait sur la requête
            # externe ; elles ne doivent pas doubler les minutes de ce médecin.
            filtered = model_admin.get_queryset(request).filter(
                specialties__in=[self.specialty.pk, second_specialty.pk],
            ).distinct().get(pk=self.doctor.pk)
            self.assertEqual(model_admin.confirmed_duration_today(filtered), 60)

            response = self.client.get(
                reverse("admin:AccountApp_doctor_changelist"),
                {"specialties__id__exact": self.specialty.pk},
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                [(doctor.pk, doctor._confirmed_minutes_today) for doctor in response.context["cl"].result_list],
                [(self.doctor.pk, 60)],
            )
