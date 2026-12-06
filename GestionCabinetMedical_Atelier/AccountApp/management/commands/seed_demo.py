"""Données fictives pour vérifier les ateliers sans effacer la base existante."""

import os
from datetime import date, datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment


class Command(BaseCommand):
    help = (
        "Ajoute les données fictives du rendu et le groupe Secrétaires. "
        "Une relance conserve les données et les mots de passe existants."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            help="Mot de passe initial de secretaire1, ou DJANGO_DEMO_PASSWORD.",
        )
        parser.add_argument(
            "--create-admin", action="store_true",
            help="Crée un administrateur uniquement si aucun n'est déjà actif.",
        )
        parser.add_argument("--admin-username", default="admin_demo")
        parser.add_argument(
            "--admin-password",
            help="Mot de passe initial de l'admin, ou DJANGO_DEMO_ADMIN_PASSWORD.",
        )

    def handle(self, *args, **options):
        try:
            with transaction.atomic():
                group = self._secretary_group()
                secretary, secretary_created = self._secretary(
                    group, options["password"] or os.environ.get("DJANGO_DEMO_PASSWORD")
                )
                self._demo_records()
                admin_created = False
                if options["create_admin"]:
                    admin_created = self._optional_admin(
                        options["admin_username"],
                        options["admin_password"]
                        or os.environ.get("DJANGO_DEMO_ADMIN_PASSWORD"),
                    )
        except (ValidationError, IntegrityError) as exc:
            raise CommandError(
                "Création annulée, les données existantes sont conservées : "
                f"{exc}"
            ) from exc

        self.stdout.write(self.style.SUCCESS(
            "Démonstration prête : 5 spécialités, 5 médecins, 5 patients "
            "et au moins 10 rendez-vous."
        ))
        self.stdout.write(
            f"{secretary.username} : "
            + ("compte créé avec le mot de passe fourni." if secretary_created
               else "compte existant et mot de passe conservés.")
        )
        self.stdout.write("Groupe Secrétaires : 6 permissions, aucune suppression.")
        if options["create_admin"]:
            self.stdout.write(
                f"Administrateur {options['admin_username']} créé."
                if admin_created else "Un administrateur actif existe déjà, il est conservé."
            )

    def _secretary_group(self):
        expected = (
            ("AppointmentApp", "appointment", "view_appointment"),
            ("AppointmentApp", "appointment", "add_appointment"),
            ("AppointmentApp", "appointment", "change_appointment"),
            ("AccountApp", "doctor", "view_doctor"),
            ("AccountApp", "patient", "view_patient"),
            ("AccountApp", "specialty", "view_specialty"),
        )
        permissions = []
        for app_label, model, codename in expected:
            try:
                permissions.append(Permission.objects.get(
                    content_type__app_label=app_label,
                    content_type__model=model,
                    codename=codename,
                ))
            except Permission.DoesNotExist as exc:
                raise CommandError("Exécutez migrate avant seed_demo.") from exc

        group, created = Group.objects.get_or_create(name="Secrétaires")
        permission_ids = {permission.pk for permission in permissions}
        if created:
            group.permissions.set(permissions)
        elif set(group.permissions.values_list("pk", flat=True)) != permission_ids:
            raise CommandError(
                "Le groupe Secrétaires existe avec d'autres permissions. "
                "Aucune permission existante n'a été modifiée."
            )
        return group

    def _secretary(self, group, password):
        User = get_user_model()
        user = User.objects.filter(username="secretaire1").first()
        if user is not None:
            expected = {
                f"{permission.content_type.app_label}.{permission.codename}"
                for permission in group.permissions.select_related("content_type")
            }
            if (
                not user.is_active or not user.is_staff or user.is_superuser
                or not user.groups.filter(pk=group.pk).exists()
                or user.get_all_permissions() != expected
            ):
                raise CommandError(
                    "Le compte secretaire1 existe avec une autre configuration. "
                    "Son mot de passe et ses droits sont conservés."
                )
            return user, False

        user = User(
            username="secretaire1", first_name="Secrétaire", last_name="Démo",
            email="secretaire1@example.invalid", is_staff=True, is_superuser=False,
        )
        self._set_initial_password(user, password, "--password / DJANGO_DEMO_PASSWORD")
        user.full_clean()
        user.save()
        user.groups.add(group)
        return user, True

    @staticmethod
    def _set_initial_password(user, password, option):
        if not password:
            raise CommandError(f"Un mot de passe initial est requis : {option}.")
        validate_password(password, user=user)
        user.set_password(password)

    def _optional_admin(self, username, password):
        User = get_user_model()
        if User.objects.filter(is_superuser=True, is_active=True).exists():
            return False
        if User.objects.filter(username=username).exists():
            raise CommandError(
                f"Le nom {username} est déjà utilisé. Aucun compte n'a été modifié."
            )
        user = User(
            username=username, email="admin-demo@example.invalid",
            is_staff=True, is_superuser=True,
        )
        self._set_initial_password(
            user, password, "--admin-password / DJANGO_DEMO_ADMIN_PASSWORD"
        )
        user.full_clean()
        user.save()
        return True

    def _demo_records(self):
        specialties = []
        for name in (
            "Cardiologie", "Dermatologie", "Médecine générale",
            "Pédiatrie", "Ophtalmologie",
        ):
            # Le nom n'est pas unique dans le modèle : garder les doublons existants.
            specialty = Specialty.objects.filter(name=name).order_by("pk").first()
            if specialty is None:
                specialty = Specialty.objects.create(name=name)
            specialties.append(specialty)
        first_names = ("Amal", "Karim", "Nadia", "Sami", "Leila")
        future_day = timezone.localdate() + timedelta(days=7)
        start = timezone.make_aware(datetime.combine(future_day, time(9)))

        for index, first_name in enumerate(first_names, start=1):
            doctor_username = f"atelier_demo_doctor_{index}"
            doctor, created = self._person(
                Doctor, doctor_username,
                first_name=first_name, last_name=f"Médecin Démo {index}",
                license_number=f"DM{index:04d}", phone=f"2100000{index}",
            )
            if created:
                doctor.specialties.add(specialties[index - 1], specialties[index % 5])

            patient, _ = self._person(
                Patient, f"atelier_demo_patient_{index}",
                first_name=f"Patient {index}", last_name="Démo",
                national_id=f"9900000{index}", phone=f"5500000{index}",
                birth_date=date(1990 + index, index, 10),
            )

            # Ces couples appartiennent à la démo. On garde aussi leurs RDV modifiés.
            existing_count = Appointment.objects.filter(
                doctor=doctor, patient=patient
            ).count()
            for slot in range(existing_count, 2):
                appointment_date = start + timedelta(hours=(index - 1) * 3 + slot)
                # Une suppression de test peut laisser occupé le créneau calculé.
                while Appointment.objects.filter(
                    doctor=doctor, appointment_date=appointment_date
                ).exists():
                    appointment_date += timedelta(hours=1)
                appointment = Appointment(
                    doctor=doctor, patient=patient,
                    reason=f"Consultation fictive {index}.{slot + 1}",
                    appointment_date=appointment_date,
                    duration_minutes=30 if slot == 0 else 45,
                    status=(Appointment.Status.PENDING, Appointment.Status.CONFIRMED)[slot],
                )
                appointment.full_clean()
                appointment.save()

    @staticmethod
    def _person(model, username, **fields):
        email = f"{username}@example.invalid"
        User = get_user_model()
        existing_user = User.objects.filter(username=username).first()
        if existing_user is not None:
            person = model.objects.filter(pk=existing_user.pk).first()
            if person is None or person.email != email:
                raise CommandError(
                    f"Le nom {username} appartient déjà à un autre compte. "
                    "Aucun compte existant n'a été modifié."
                )
            return person, False

        person = model(username=username, email=email, **fields)
        person.set_unusable_password()
        person.full_clean()
        person.save()
        return person, True
