"""Prépare le TP catalogue sans remplacer les données ou comptes existants."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from catalog.models import Product


DEMO_PRODUCTS = (
    ("Cahier A5 Démo", "Cahier de démonstration, 100 pages.", "4.50", 30),
    ("Stylo bleu Démo", "Stylo à bille pour le TP catalogue.", "1.20", 100),
    ("Crayon Démo", "Crayon graphite fictif.", "0.80", 60),
    ("Gomme Démo", "Gomme blanche de démonstration.", "0.60", 40),
    ("Règle Démo", "Règle de 30 cm pour les données de test.", "2.00", 25),
    ("Classeur Démo", "Classeur de bureau fictif.", "8.50", 15),
    ("Bloc-notes Démo", "Bloc de notes, format A6.", "3.20", 20),
    ("Surligneur Démo", "Surligneur jaune de démonstration.", "2.40", 35),
    ("Trousse Démo", "Trousse de rangement fictive.", "12.00", 10),
    ("Agrafeuse Démo", "Agrafeuse de bureau pour le TP.", "15.90", 8),
)


class Command(BaseCommand):
    help = (
        "Ajoute 10 produits fictifs et le groupe Gestionnaires Catalogue. "
        "Une relance conserve les produits, utilisateurs et mots de passe existants."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--create-manager", action="store_true",
            help="Crée un compte équipe, sans privilège superutilisateur.",
        )
        parser.add_argument("--username", default="gestionnaire_catalogue")
        parser.add_argument(
            "--password", help="Mot de passe initial requis avec --create-manager.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["create_manager"] and not options["password"]:
            raise CommandError("--create-manager exige --password.")
        if options["password"] and not options["create_manager"]:
            raise CommandError("Utilisez --create-manager pour créer un compte avec --password.")

        permissions = list(Permission.objects.filter(
            content_type__app_label="catalog", content_type__model="product",
            codename__in=("view_product", "add_product", "change_product", "delete_product"),
        ))
        if len(permissions) != 4:
            raise CommandError("Exécutez migrate avant seed_catalog_demo.")
        group, _ = Group.objects.get_or_create(name="Gestionnaires Catalogue")
        group.permissions.add(*permissions)

        created_count = 0
        for name, description, price, quantity in DEMO_PRODUCTS:
            # Le nom n'est pas unique : réutiliser le premier produit sans modifier les autres.
            if Product.objects.filter(name=name).exists():
                continue
            product = Product(
                name=name, description=description, price=Decimal(price),
                quantity=quantity, is_available=True,
            )
            product.full_clean()
            product.save()
            created_count += 1

        if options["create_manager"]:
            self._create_manager(group, options["username"], options["password"])

        self.stdout.write(self.style.SUCCESS(
            f"Catalogue prêt : {created_count} produit(s) ajouté(s). "
            "Groupe Gestionnaires Catalogue configuré pour le CRUD des produits."
        ))

    def _create_manager(self, group, username, password):
        User = get_user_model()
        if User.objects.filter(username=username).exists():
            self.stdout.write(
                f"{username} : compte existant, mot de passe et droits conservés."
            )
            return
        user = User(username=username, is_active=True, is_staff=True, is_superuser=False)
        try:
            validate_password(password, user=user)
            user.set_password(password)
            user.full_clean()
        except ValidationError as exc:
            raise CommandError("Compte non créé : " + "; ".join(exc.messages)) from exc
        user.save()
        user.groups.add(group)
        self.stdout.write(f"{username} : compte gestionnaire créé avec le mot de passe fourni.")
