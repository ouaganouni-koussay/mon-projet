from datetime import date, datetime, time, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient

from .models import Appointment


class AppointmentAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = get_user_model().objects.create_superuser(
            username="admin", password="AtelierAdmin938!"
        )
        cls.doctor = Doctor.objects.create_user(
            username="medecin", last_name="Ben Ali", first_name="Ines",
            license_number="MED001", phone="22123456",
        )
        cls.patient = Patient.objects.create_user(
            username="patient", last_name="Mansour", first_name="Amine",
            national_id="01234567", phone="55123456", birth_date=date(2000, 1, 1),
        )
        cls.secretary = get_user_model().objects.create_user(
            username="secretaire1", password="Secretaire938!", is_staff=True
        )
        group = Group.objects.create(name="Secrétaires")
        group.permissions.set(Permission.objects.filter(
            content_type__app_label="AppointmentApp",
            codename__in=("view_appointment", "add_appointment", "change_appointment"),
        ) | Permission.objects.filter(
            content_type__app_label="AccountApp",
            codename__in=("view_doctor", "view_patient", "view_specialty"),
        ))
        cls.secretary.groups.add(group)

    def setUp(self):
        self.client.force_login(self.admin)

    def appointment(self, **changes):
        values = {
            "doctor": self.doctor, "patient": self.patient,
            "reason": "Consultation", "appointment_date": timezone.now() + timedelta(days=2),
        }
        values.update(changes)
        return Appointment.objects.create(**values)

    def test_appointment_forms_render_automatic_readonly_dates(self):
        appointment = self.appointment()
        for url in (
            reverse("admin:AppointmentApp_appointment_add"),
            reverse("admin:AppointmentApp_appointment_change", args=(appointment.pk,)),
        ):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertNotIn("created_at", response.context["adminform"].form.fields)
                self.assertNotIn("updated_at", response.context["adminform"].form.fields)

    def test_search_finds_related_patient_and_doctor_identifiers(self):
        appointment = self.appointment()
        for query in ("Mansour", "01234567", "Ben", "MED001", "medecin", "30"):
            with self.subTest(query=query):
                response = self.client.get(
                    reverse("admin:AppointmentApp_appointment_changelist"), {"q": query}
                )
                self.assertEqual(list(response.context["cl"].queryset), [appointment])

    def test_custom_date_filters_use_local_days_and_monday_week_boundary(self):
        local_zone = timezone.get_default_timezone()
        today = date(2026, 11, 26)
        now = timezone.make_aware(datetime.combine(today, time(12)), local_zone)
        monday = today - timedelta(days=today.weekday())

        def at(day, hour=10):
            return timezone.make_aware(datetime.combine(day, time(hour)), local_zone)

        previous_week = self.appointment(appointment_date=at(monday - timedelta(days=1)))
        week_start = self.appointment(appointment_date=at(monday))
        this_morning = self.appointment(appointment_date=at(today, 8))
        this_evening = self.appointment(appointment_date=at(today, 18))
        next_week = self.appointment(appointment_date=at(monday + timedelta(days=7)))
        expected = {
            "today": {this_morning.pk, this_evening.pk},
            "week": {week_start.pk, this_morning.pk, this_evening.pk},
            "upcoming": {this_evening.pk, next_week.pk},
        }
        with patch("AppointmentApp.admin.timezone.localdate", return_value=today), patch(
            "AppointmentApp.admin.timezone.now", return_value=now
        ):
            for filter_value, identifiers in expected.items():
                with self.subTest(filter=filter_value):
                    response = self.client.get(
                        reverse("admin:AppointmentApp_appointment_changelist"),
                        {"date_range": filter_value},
                    )
                    self.assertSetEqual(
                        set(response.context["cl"].queryset.values_list("pk", flat=True)),
                        identifiers,
                    )
        self.assertTrue(Appointment.objects.filter(pk=previous_week.pk).exists())

    def test_list_is_paginated_and_ordered_with_latest_appointment_first(self):
        base = timezone.now() + timedelta(days=2)
        appointments = [self.appointment(appointment_date=base + timedelta(days=i)) for i in range(3)]
        response = self.client.get(reverse("admin:AppointmentApp_appointment_changelist"))
        self.assertEqual(list(response.context["cl"].result_list), list(reversed(appointments))[:2])
        self.assertTrue(response.context["cl"].multi_page)

    def test_secretary_can_confirm_and_cancel_past_appointments_without_delete_permission(self):
        appointment = self.appointment(appointment_date=timezone.now() - timedelta(days=1))
        self.client.force_login(self.secretary)
        url = reverse("admin:AppointmentApp_appointment_changelist")
        response = self.client.get(url)
        actions = response.context["action_form"].fields["action"].choices
        self.assertIn("confirm_appointments", dict(actions))
        self.assertIn("cancel_appointments", dict(actions))
        self.assertNotIn("delete_selected", dict(actions))
        for action, status in (
            ("confirm_appointments", Appointment.Status.CONFIRMED),
            ("cancel_appointments", Appointment.Status.CANCELLED),
        ):
            with self.subTest(action=action):
                response = self.client.post(url, {
                    "action": action, "_selected_action": [appointment.pk], "index": "0",
                })
                self.assertEqual(response.status_code, 302)
                appointment.refresh_from_db()
                self.assertEqual(appointment.status, status)
        self.assertEqual(self.client.get(reverse(
            "admin:AppointmentApp_appointment_delete", args=(appointment.pk,)
        )).status_code, 403)
        self.assertEqual(self.client.get(reverse("admin:AccountApp_doctor_add")).status_code, 403)
        self.assertEqual(self.client.get(reverse(
            "admin:AccountApp_patient_change", args=(self.patient.pk,)
        )).status_code, 200)

    def test_view_only_staff_cannot_run_status_actions(self):
        viewer = get_user_model().objects.create_user(username="observateur", is_staff=True)
        viewer.user_permissions.add(Permission.objects.get(
            content_type__app_label="AppointmentApp", codename="view_appointment"
        ))
        appointment = self.appointment()
        self.client.force_login(viewer)
        response = self.client.post(reverse("admin:AppointmentApp_appointment_changelist"), {
            "action": "confirm_appointments", "_selected_action": [appointment.pk], "index": "0",
        })
        self.assertIn(response.status_code, (200, 302, 403))
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.Status.PENDING)
