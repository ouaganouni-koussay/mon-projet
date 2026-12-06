"""Contrat REST vérifié sur une base temporaire, sans données réelles."""

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from AccountApp.models import Doctor, Patient, Specialty
from .models import Appointment


class AppointmentAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.admin = User.objects.create_superuser(
            username="api_admin", password="Test-api-only-492!",
        )
        cls.secretary = User.objects.create_user(
            username="api_secretary", password="Test-api-only-493!", is_staff=True,
        )
        cls.staff_without_permissions = User.objects.create_user(
            username="api_staff_without_permissions", is_staff=True,
        )
        cls.ordinary_user = User.objects.create_user(username="api_ordinary")
        group = Group.objects.create(name="Secrétaires API test")
        required = {
            "view_appointment", "add_appointment", "change_appointment",
            "view_doctor", "view_patient", "view_specialty",
        }
        group.permissions.set(Permission.objects.filter(codename__in=required))
        cls.secretary.groups.add(group)
        cls.specialty = Specialty.objects.create(name="Cardiologie API")
        cls.doctor = Doctor.objects.create(
            username="api_doctor", first_name="Amal", last_name="Test",
            license_number="API001", phone="21000001",
        )
        cls.doctor.specialties.add(cls.specialty)
        cls.patient = Patient.objects.create(
            username="api_patient", first_name="Nadia", last_name="Test",
            national_id="99000001", phone="55000001", birth_date=date(1990, 1, 1),
        )
        cls.future = (timezone.now() + timedelta(days=10)).replace(microsecond=0)
        cls.appointment = Appointment.objects.create(
            doctor=cls.doctor, patient=cls.patient,
            appointment_date=cls.future, reason="Consultation test",
        )

    def setUp(self):
        self.client = APIClient()
        self.list_url = reverse("api-appointment-list")
        self.detail_url = reverse("api-appointment-detail", args=[self.appointment.pk])

    def payload(self, **changes):
        payload = {
            "doctor": self.doctor.pk,
            "patient": self.patient.pk,
            "appointment_date": (self.future + timedelta(hours=1)).isoformat(),
            "reason": "Nouvelle consultation",
        }
        payload.update(changes)
        return payload

    def test_anonymous_cannot_read_records_or_api_root(self):
        for url in [
            self.list_url, self.detail_url, reverse("api-doctor-list"),
            reverse("api-patient-list"), reverse("api-specialty-list"), reverse("api-root"),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_logged_in_non_staff_cannot_read_records(self):
        self.client.force_login(self.ordinary_user)
        self.assertEqual(self.client.get(self.list_url).status_code, 403)

    def test_staff_requires_view_permission_even_for_get(self):
        self.client.force_login(self.staff_without_permissions)
        self.assertEqual(self.client.get(self.list_url).status_code, 403)
        self.assertEqual(self.client.get(reverse("api-doctor-list")).status_code, 403)

    def test_secretary_can_read_all_four_resources_without_credentials_in_output(self):
        self.client.force_login(self.secretary)
        for name in ["api-doctor-list", "api-patient-list", "api-specialty-list", "api-appointment-list"]:
            with self.subTest(resource=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertIsInstance(response.json(), list)
        patient = self.client.get(reverse("api-patient-detail", args=[self.patient.pk])).json()
        self.assertEqual(set(patient), {"id", "username", "first_name", "last_name"})
        doctor = self.client.get(reverse("api-doctor-detail", args=[self.doctor.pk])).json()
        self.assertEqual(doctor["specialties"], [{"id": self.specialty.pk, "name": self.specialty.name}])
        self.assertNotIn("password", doctor)

    def test_secretary_can_create_and_edit_but_cannot_delete(self):
        self.client.force_login(self.secretary)
        created = self.client.post(self.list_url, self.payload(), format="json")
        self.assertEqual(created.status_code, 201, created.data)
        self.assertEqual(created.data["status"], Appointment.Status.PENDING)
        self.assertEqual(created.data["duration_minutes"], 30)
        url = reverse("api-appointment-detail", args=[created.data["id"]])
        modified = self.client.patch(url, {"status": Appointment.Status.CONFIRMED}, format="json")
        self.assertEqual(modified.status_code, 200, modified.data)
        self.assertEqual(self.client.delete(url).status_code, 403)
        self.assertTrue(Appointment.objects.filter(pk=created.data["id"]).exists())

    def test_superuser_crud_and_read_only_timestamps(self):
        self.client.force_login(self.admin)
        payload = self.payload(id=987654, created_at="2000-01-01T00:00:00Z")
        created = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(created.status_code, 201, created.data)
        self.assertNotEqual(created.data["id"], 987654)
        self.assertFalse(created.data["created_at"].startswith("2000"))
        url = reverse("api-appointment-detail", args=[created.data["id"]])
        replacement = self.payload(reason="Motif remplacé", status=Appointment.Status.CONFIRMED)
        modified = self.client.put(url, replacement, format="json")
        self.assertEqual(modified.status_code, 200, modified.data)
        self.assertEqual(modified.data["reason"], "Motif remplacé")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Appointment.objects.filter(pk=created.data["id"]).exists())

    def test_missing_required_fields_and_unknown_related_ids_return_400(self):
        self.client.force_login(self.admin)
        missing = self.client.post(self.list_url, {}, format="json")
        self.assertEqual(missing.status_code, 400)
        self.assertIn("doctor", missing.data)
        invalid = self.client.post(self.list_url, self.payload(patient=999999), format="json")
        self.assertEqual(invalid.status_code, 400)
        self.assertIn("patient", invalid.data)

    def test_past_date_on_create_returns_error_without_write(self):
        self.client.force_login(self.admin)
        before = Appointment.objects.count()
        response = self.client.post(self.list_url, self.payload(
            appointment_date=(timezone.now() - timedelta(days=1)).isoformat(),
        ), format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("appointment_date", response.data)
        self.assertEqual(Appointment.objects.count(), before)

    def test_duplicate_doctor_date_returns_400(self):
        self.client.force_login(self.admin)
        response = self.client.post(self.list_url, self.payload(
            appointment_date=self.future.isoformat(),
        ), format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("non_field_errors", response.data)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_patch_to_occupied_date_returns_400_and_keeps_original(self):
        other = Appointment.objects.create(
            doctor=self.doctor, patient=self.patient, reason="Autre créneau",
            appointment_date=self.future + timedelta(hours=2),
        )
        self.client.force_login(self.admin)
        response = self.client.patch(self.detail_url, {
            "appointment_date": other.appointment_date.isoformat(),
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.appointment_date, self.future)

    def test_existing_past_appointment_accepts_unchanged_date_status_update(self):
        past = timezone.now() - timedelta(days=2)
        Appointment.objects.filter(pk=self.appointment.pk).update(appointment_date=past)
        self.client.force_login(self.admin)
        response = self.client.patch(self.detail_url, {
            "status": Appointment.Status.CONFIRMED, "appointment_date": past.isoformat(),
        }, format="json")
        self.assertEqual(response.status_code, 200, response.data)
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.CONFIRMED)
        self.assertEqual(self.appointment.appointment_date, past)

    def test_changing_to_another_past_date_is_refused(self):
        self.client.force_login(self.admin)
        response = self.client.patch(self.detail_url, {
            "appointment_date": (timezone.now() - timedelta(days=3)).isoformat(),
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("appointment_date", response.data)

    def test_invalid_status_duration_and_prescription_extension_are_refused(self):
        self.client.force_login(self.admin)
        for changes in [{"status": "UNKNOWN"}, {"duration_minutes": -1}]:
            with self.subTest(changes=changes):
                response = self.client.patch(self.detail_url, changes, format="json")
                self.assertEqual(response.status_code, 400)
        upload = SimpleUploadedFile("note.txt", b"not a PDF", content_type="text/plain")
        response = self.client.patch(self.detail_url, {"prescription": upload}, format="multipart")
        self.assertEqual(response.status_code, 400)
        self.assertIn("prescription", response.data)

    def test_read_only_resource_does_not_accept_create(self):
        self.client.force_login(self.admin)
        response = self.client.post(reverse("api-specialty-list"), {"name": "New"}, format="json")
        self.assertEqual(response.status_code, 405)
        self.assertEqual(Specialty.objects.count(), 1)

    def test_absent_detail_is_404(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("api-appointment-detail", args=[999999])).status_code, 404)

    def test_authenticated_unsafe_request_requires_csrf(self):
        csrf_client = APIClient(enforce_csrf_checks=True)
        csrf_client.force_login(self.admin)
        response = csrf_client.post(self.list_url, self.payload(), format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Appointment.objects.count(), 1)
