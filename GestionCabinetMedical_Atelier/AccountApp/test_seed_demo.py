import secrets
from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment


class DemoCommandTests(TestCase):
    def seed(self, **options):
        values = {"password": secrets.token_urlsafe(24), "stdout": StringIO()}
        values.update(options)
        call_command("seed_demo", **values)
        return values["stdout"].getvalue()

    def test_creates_fictitious_data_and_only_the_expected_secretary_permissions(self):
        password = secrets.token_urlsafe(24)
        self.seed(password=password)
        self.assertEqual(Specialty.objects.count(), 5)
        self.assertEqual(Doctor.objects.count(), 5)
        self.assertEqual(Patient.objects.count(), 5)
        self.assertEqual(Appointment.objects.count(), 10)
        self.assertTrue(all(
            appointment.appointment_date > timezone.now()
            for appointment in Appointment.objects.all()
        ))
        self.assertTrue(all(not user.has_usable_password() for user in Doctor.objects.all()))
        self.assertTrue(all(not user.has_usable_password() for user in Patient.objects.all()))

        secretary = get_user_model().objects.get(username="secretaire1")
        self.assertTrue(secretary.is_staff)
        self.assertFalse(secretary.is_superuser)
        self.assertTrue(secretary.check_password(password))
        self.assertSetEqual(secretary.get_all_permissions(), {
            "AccountApp.view_doctor", "AccountApp.view_patient",
            "AccountApp.view_specialty", "AppointmentApp.view_appointment",
            "AppointmentApp.add_appointment", "AppointmentApp.change_appointment",
        })

    def test_rerun_preserves_passwords_and_modified_demo_data(self):
        password = secrets.token_urlsafe(24)
        self.seed(password=password)
        doctor = Doctor.objects.first()
        doctor.phone = "22999999"
        doctor.save()
        appointment = Appointment.objects.first()
        appointment.reason = "Motif modifié dans l'administration"
        appointment.save()
        first_pks = list(Appointment.objects.values_list("pk", flat=True))

        self.seed(password=secrets.token_urlsafe(24))
        self.assertEqual(Doctor.objects.count(), 5)
        self.assertEqual(Patient.objects.count(), 5)
        self.assertEqual(Appointment.objects.count(), 10)
        self.assertEqual(list(Appointment.objects.values_list("pk", flat=True)), first_pks)
        doctor.refresh_from_db()
        appointment.refresh_from_db()
        self.assertEqual(doctor.phone, "22999999")
        self.assertEqual(appointment.reason, "Motif modifié dans l'administration")
        self.assertTrue(get_user_model().objects.get(username="secretaire1").check_password(password))

    def test_existing_unrelated_data_is_preserved(self):
        user = get_user_model().objects.create_user(username="personnel_existant")
        specialty = Specialty.objects.create(name="Spécialité existante")
        original_password = user.password
        self.seed()
        user.refresh_from_db()
        self.assertEqual(user.password, original_password)
        self.assertFalse(user.is_staff)
        self.assertTrue(Specialty.objects.filter(pk=specialty.pk).exists())

    def test_existing_duplicate_specialty_names_are_preserved(self):
        first = Specialty.objects.create(name="Cardiologie")
        second = Specialty.objects.create(name="Cardiologie")
        self.seed()
        self.assertTrue(Specialty.objects.filter(pk=first.pk).exists())
        self.assertTrue(Specialty.objects.filter(pk=second.pk).exists())
        self.assertEqual(Specialty.objects.filter(name="Cardiologie").count(), 2)
        self.assertEqual(Doctor.objects.count(), 5)

    def test_rerun_can_fill_a_deleted_demo_appointment_without_a_collision(self):
        self.seed()
        doctor = Doctor.objects.get(username="atelier_demo_doctor_1")
        appointments = list(Appointment.objects.filter(doctor=doctor))
        appointments[0].delete()
        remaining_pk = appointments[1].pk
        self.seed()
        self.assertEqual(Appointment.objects.count(), 10)
        self.assertEqual(Appointment.objects.filter(doctor=doctor).count(), 2)
        self.assertTrue(Appointment.objects.filter(pk=remaining_pk).exists())

    def test_wrong_existing_secretary_group_is_not_rewritten(self):
        group = Group.objects.create(name="Secrétaires")
        permission = Permission.objects.get(
            content_type__app_label="AppointmentApp", codename="delete_appointment"
        )
        group.permissions.add(permission)
        with self.assertRaisesMessage(CommandError, "d'autres permissions"):
            self.seed()
        self.assertEqual(list(group.permissions.values_list("pk", flat=True)), [permission.pk])
        self.assertFalse(Doctor.objects.exists())
        self.assertFalse(get_user_model().objects.filter(username="secretaire1").exists())

    def test_account_collision_rolls_back_all_demo_insertions(self):
        user = get_user_model().objects.create_user(username="atelier_demo_doctor_3")
        with self.assertRaisesMessage(CommandError, "un autre compte"):
            self.seed()
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertTrue(get_user_model().objects.filter(pk=user.pk).exists())
        self.assertFalse(Group.objects.exists())
        self.assertFalse(Specialty.objects.exists())
        self.assertFalse(Appointment.objects.exists())

    def test_existing_secretary_is_not_promoted_or_given_a_new_password(self):
        password = secrets.token_urlsafe(24)
        user = get_user_model().objects.create_user(
            username="secretaire1", password=password
        )
        with self.assertRaisesMessage(CommandError, "une autre configuration"):
            self.seed()
        user.refresh_from_db()
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password(password))
        self.assertFalse(user.groups.exists())
        self.assertFalse(Group.objects.exists())

    def test_optional_admin_creation_and_rerun_preserve_admin_password(self):
        password = secrets.token_urlsafe(24)
        self.seed(create_admin=True, admin_password=password)
        admin = get_user_model().objects.get(username="admin_demo")
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.check_password(password))
        self.seed(create_admin=True, admin_password=secrets.token_urlsafe(24))
        admin.refresh_from_db()
        self.assertTrue(admin.check_password(password))
        self.assertEqual(get_user_model().objects.filter(is_superuser=True).count(), 1)

    def test_an_existing_active_admin_is_kept_without_creating_another(self):
        password = secrets.token_urlsafe(24)
        admin = get_user_model().objects.create_superuser(
            username="administrateur_existant", password=password
        )
        self.seed(create_admin=True)
        admin.refresh_from_db()
        self.assertTrue(admin.check_password(password))
        self.assertFalse(get_user_model().objects.filter(username="admin_demo").exists())

    def test_new_secretary_requires_an_explicit_initial_password(self):
        from unittest.mock import patch

        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaisesMessage(CommandError, "mot de passe initial"):
                self.seed(password=None)
        self.assertFalse(Group.objects.exists())
        self.assertFalse(get_user_model().objects.exists())
