from datetime import date, timedelta

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient
from .models import Appointment


class AppointmentViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.doctor = Doctor.objects.create_user(
            username="medecin_vue", first_name="Ines", last_name="Mansour",
            license_number="MED001", phone="22123456",
        )
        cls.other_doctor = Doctor.objects.create_user(
            username="autre_medecin", license_number="MED002", phone="22123457",
        )
        cls.patient = Patient.objects.create_user(
            username="patient_vue", first_name="Sarra", last_name="Trabelsi",
            national_id="01234567", phone="55123456", birth_date=date(2000, 1, 1),
        )
        cls.other_patient = Patient.objects.create_user(
            username="autre_patient", national_id="01234568", phone="55123457",
            birth_date=date(1999, 1, 1),
        )
        cls.future = (timezone.now() + timedelta(days=3)).replace(second=0, microsecond=0)
        cls.pending = Appointment.objects.create(
            doctor=cls.doctor, patient=cls.patient, reason="Contrôle annuel",
            appointment_date=cls.future,
        )
        cls.confirmed = Appointment.objects.create(
            doctor=cls.doctor, patient=cls.patient, reason="Consultation confirmée",
            appointment_date=cls.future + timedelta(hours=1),
            status=Appointment.Status.CONFIRMED,
        )
        cls.cancelled = Appointment.objects.create(
            doctor=cls.doctor, patient=cls.patient, reason="Consultation annulée",
            appointment_date=cls.future + timedelta(hours=2),
            status=Appointment.Status.CANCELLED,
        )
        cls.foreign = Appointment.objects.create(
            doctor=cls.other_doctor, patient=cls.other_patient, reason="Autre dossier",
            appointment_date=cls.future,
        )

    def date_input(self, value):
        return timezone.localtime(value).strftime("%Y-%m-%dT%H:%M")

    def create_data(self, **changes):
        data = {
            "doctor": self.doctor.pk,
            "appointment_date": self.date_input(self.future + timedelta(days=2)),
            "reason": "Nouvelle consultation",
        }
        data.update(changes)
        return data

    def update_url(self, appointment=None, patient=None):
        return reverse("update_rdv", args=[
            (patient or self.patient).pk, (appointment or self.pending).pk,
        ])

    def test_list_views_render_chronological_appointments(self):
        expected = list(Appointment.objects.order_by("appointment_date", "pk"))
        for name in ("list_rdv", "list_rdv_function"):
            with self.subTest(route=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, "Mansour")
                self.assertEqual(list(response.context["appointments"]), expected)
                self.assertContains(response, reverse("rdv_details", args=[self.pending.pk]))

    def test_reason_only_edit_of_past_appointment_preserves_timestamp_precision(self):
        original = (timezone.now() - timedelta(days=2)).replace(second=37, microsecond=123456)
        Appointment.objects.filter(pk=self.pending.pk).update(appointment_date=original)
        self.pending.refresh_from_db()
        response = self.client.post(self.update_url(), {
            "appointment_date": self.date_input(original), "reason": "Motif complété",
        })
        self.assertRedirects(response, reverse("mes_rdv", args=[self.patient.pk]))
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.appointment_date, original)
        self.assertEqual(self.pending.reason, "Motif complété")

    def test_status_filter_maps_french_url_to_model_status(self):
        for slug, status in (
            ("en-attente", Appointment.Status.PENDING),
            ("confirme", Appointment.Status.CONFIRMED),
            ("annule", Appointment.Status.CANCELLED),
        ):
            with self.subTest(slug=slug):
                response = self.client.get(reverse("list_rdv_status", args=[slug]))
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["appointments"])
                self.assertTrue(all(a.status == status for a in response.context["appointments"]))

    def test_status_regex_rejects_unrecognised_or_partial_paths(self):
        for suffix in ("inconnu/", "Confirme/", "confirmetruc/", "confirme/extra/"):
            with self.subTest(suffix=suffix):
                self.assertEqual(self.client.get("/rdv/rendez-vous/" + suffix).status_code, 404)

    def test_patient_list_is_scoped_chronological_and_formatted(self):
        response = self.client.get(reverse("mes_rdv", args=[self.patient.pk]))
        self.assertEqual(list(response.context["appointments"]), [self.pending, self.confirmed, self.cancelled])
        self.assertContains(response, timezone.localtime(self.future).strftime("%d/%m/%Y %H:%M"))
        self.assertContains(response, "En attente")
        self.assertContains(response, reverse("detail_rdv", args=[self.patient.pk, self.pending.pk]))
        self.assertNotContains(response, "Autre dossier")
        self.assertEqual(self.client.get(reverse("mes_rdv", args=[999999])).status_code, 404)

    def test_detail_views_and_optional_prescription_link(self):
        patient_url = reverse("detail_rdv", args=[self.patient.pk, self.pending.pk])
        for url in (patient_url, reverse("rdv_details", args=[self.pending.pk])):
            self.assertContains(self.client.get(url), "Aucune ordonnance")
        self.pending.prescription = "prescriptions/exemple.pdf"
        self.pending.save(update_fields=["prescription"])
        response = self.client.get(patient_url)
        self.assertContains(response, "/media/prescriptions/exemple.pdf")
        self.assertNotContains(response, "Aucune ordonnance")
        self.assertEqual(self.pending.get_absolute_url(), reverse("rdv_details", args=[self.pending.pk]))

    def test_patient_detail_rejects_another_patients_appointment(self):
        url = reverse("detail_rdv", args=[self.patient.pk, self.foreign.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.get(reverse("rdv_details", args=[999999])).status_code, 404)

    def test_create_associates_url_patient_and_forces_pending_status(self):
        count = Appointment.objects.count()
        url = reverse("prendre_rdv", args=[self.patient.pk])
        response = self.client.post(url, self.create_data(
            patient=self.other_patient.pk, status=Appointment.Status.CONFIRMED,
        ))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Appointment.objects.count(), count + 1)
        created = Appointment.objects.latest("pk")
        self.assertEqual(created.patient, self.patient)
        self.assertEqual(created.status, Appointment.Status.PENDING)
        self.assertEqual(created.reason, "Nouvelle consultation")

    def test_create_form_has_only_patient_editable_fields(self):
        response = self.client.get(reverse("prendre_rdv", args=[self.patient.pk]))
        self.assertEqual(set(response.context["form"].fields), {"doctor", "appointment_date", "reason"})
        self.assertEqual(self.client.get(reverse("prendre_rdv", args=[999999])).status_code, 404)

    def test_create_rejects_past_date_without_saving(self):
        count = Appointment.objects.count()
        response = self.client.post(reverse("prendre_rdv", args=[self.patient.pk]), self.create_data(
            appointment_date=self.date_input(timezone.now() - timedelta(days=1)),
        ))
        self.assertEqual(response.status_code, 200)
        self.assertIn("appointment_date", response.context["form"].errors)
        self.assertEqual(Appointment.objects.count(), count)

    def test_create_rejects_busy_doctor_with_form_error(self):
        count = Appointment.objects.count()
        response = self.client.post(reverse("prendre_rdv", args=[self.patient.pk]), self.create_data(
            appointment_date=self.date_input(self.future),
        ))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Appointment.objects.count(), count)

    def test_pending_update_changes_date_and_reason_without_tampering(self):
        response = self.client.post(self.update_url(), {
            "appointment_date": self.date_input(self.future + timedelta(days=1)),
            "reason": "Motif corrigé", "patient": self.other_patient.pk,
            "doctor": self.other_doctor.pk, "status": Appointment.Status.CONFIRMED,
        })
        self.assertEqual(response.status_code, 302)
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.reason, "Motif corrigé")
        self.assertEqual(self.pending.patient, self.patient)
        self.assertEqual(self.pending.doctor, self.doctor)
        self.assertEqual(self.pending.status, Appointment.Status.PENDING)

    def test_update_only_allows_pending_and_own_patient(self):
        for appointment, patient in (
            (self.confirmed, self.patient), (self.cancelled, self.patient),
            (self.pending, self.other_patient),
        ):
            with self.subTest(pk=appointment.pk, patient=patient.pk):
                url = self.update_url(appointment, patient)
                self.assertEqual(self.client.get(url).status_code, 404)
                self.assertEqual(self.client.post(url, self.create_data()).status_code, 404)

    def test_update_duplicate_slot_is_form_error_even_without_doctor_field(self):
        response = self.client.post(self.update_url(), {
            "appointment_date": self.date_input(self.confirmed.appointment_date),
            "reason": "Déplacement impossible",
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.appointment_date, self.future)

    def test_update_rejects_rescheduling_into_past(self):
        response = self.client.post(self.update_url(), {
            "appointment_date": self.date_input(timezone.now() - timedelta(days=1)),
            "reason": "Date invalide",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("appointment_date", response.context["form"].errors)

    def test_cancel_requires_post_and_preserves_appointment(self):
        url = reverse("annuler_rdv", args=[self.patient.pk, self.confirmed.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.confirmed.refresh_from_db()
        self.assertEqual(self.confirmed.status, Appointment.Status.CONFIRMED)
        self.assertEqual(self.client.post(url).status_code, 302)
        self.confirmed.refresh_from_db()
        self.assertEqual(self.confirmed.status, Appointment.Status.CANCELLED)

    def test_cancel_cannot_target_another_patient(self):
        url = reverse("annuler_rdv", args=[self.patient.pk, self.foreign.pk])
        self.assertEqual(self.client.post(url).status_code, 404)
        self.foreign.refresh_from_db()
        self.assertEqual(self.foreign.status, Appointment.Status.PENDING)

    def test_cancelled_row_disables_cancel_button(self):
        response = self.client.get(reverse("mes_rdv", args=[self.patient.pk]))
        self.assertContains(response, "disabled")

    def test_cancel_and_delete_require_csrf(self):
        client = Client(enforce_csrf_checks=True)
        for name in ("annuler_rdv", "delete_rdv"):
            with self.subTest(route=name):
                url = reverse(name, args=[self.patient.pk, self.pending.pk])
                self.assertEqual(client.post(url).status_code, 403)
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, Appointment.Status.PENDING)

    def test_patient_delete_confirms_before_post_and_redirects_to_patients(self):
        url = reverse("delete_rdv", args=[self.patient.pk, self.pending.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Appointment.objects.filter(pk=self.pending.pk).exists())
        response = self.client.post(url)
        self.assertRedirects(response, reverse("list_patient"))
        self.assertFalse(Appointment.objects.filter(pk=self.pending.pk).exists())

    def test_patient_delete_cannot_target_another_patient(self):
        url = reverse("delete_rdv", args=[self.patient.pk, self.foreign.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url).status_code, 404)
        self.assertTrue(Appointment.objects.filter(pk=self.foreign.pk).exists())

    def test_global_create_function_and_generic_view(self):
        for offset, name in enumerate(("rdv_add", "rdv_add_function"), start=3):
            with self.subTest(route=name):
                response = self.client.post(reverse(name), self.create_data(
                    patient=self.patient.pk,
                    appointment_date=self.date_input(self.future + timedelta(days=offset)),
                ))
                self.assertEqual(response.status_code, 302)
                created = Appointment.objects.latest("pk")
                self.assertEqual(created.patient, self.patient)
                self.assertEqual(created.status, Appointment.Status.PENDING)

    def test_global_update_and_delete_with_confirmation(self):
        response = self.client.post(reverse("rdv_edit", args=[self.pending.pk]), self.create_data(
            patient=self.patient.pk, status=Appointment.Status.CONFIRMED,
        ))
        self.assertEqual(response.status_code, 302)
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, Appointment.Status.CONFIRMED)
        url = reverse("rdv_delete", args=[self.pending.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Appointment.objects.filter(pk=self.pending.pk).exists())
        self.assertRedirects(self.client.post(url), reverse("list_rdv"))
        self.assertFalse(Appointment.objects.filter(pk=self.pending.pk).exists())

    def test_empty_appointment_lists_render(self):
        Appointment.objects.all().delete()
        for url in (reverse("list_rdv"), reverse("mes_rdv", args=[self.patient.pk])):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertFalse(response.context["appointments"])
