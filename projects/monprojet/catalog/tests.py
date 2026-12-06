from datetime import timedelta
from decimal import Decimal
from io import StringIO

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Product


class ProductAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin_user = get_user_model().objects.create_superuser(
            username="admin_catalog_test", password="AdminCatalogueDemo123!",
        )
        cls.product = Product.objects.create(
            name="Alpha", description="Clavier de démonstration",
            price=Decimal("12.50"), quantity=4,
        )
        cls.available = Product.objects.create(
            name="Beta", description="Accessoire de bureau",
            price=Decimal("3.00"), quantity=10, is_available=True,
        )

    def setUp(self):
        self.client.force_login(self.admin_user)

    def form_data(self, **changes):
        values = {
            "name": "Produit ajouté", "description": "Produit du TP",
            "price": "9.90", "quantity": "5", "is_available": "on",
        }
        values.update(changes)
        return values

    def test_product_label_defaults_and_stock_value(self):
        self.assertEqual(str(self.product), "Alpha")
        self.assertFalse(self.product.is_available)
        self.assertIsNotNone(self.product.created_at)
        model_admin = admin.site._registry[Product]
        self.assertEqual(model_admin.stock_value(self.product), Decimal("50.00"))

    def test_original_home_still_displays_version_and_admin_link(self):
        response = self.client.get(reverse("catalog:accueil"))
        self.assertContains(response, "Bienvenue dans mon projet Django")
        self.assertContains(response, reverse("admin:index"))
        self.assertIn("django_version", response.context)

    def test_changelist_is_ordered_and_displays_calculated_column(self):
        response = self.client.get(reverse("admin:catalog_product_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["cl"].result_list), [self.product, self.available])
        self.assertContains(response, "Valeur du stock")

    def test_create_and_modify_product_through_admin(self):
        response = self.client.post(reverse("admin:catalog_product_add"), self.form_data())
        self.assertEqual(response.status_code, 302)
        product = Product.objects.get(name="Produit ajouté")
        self.assertEqual(product.price, Decimal("9.90"))
        self.assertTrue(product.is_available)
        response = self.client.post(
            reverse("admin:catalog_product_change", args=[product.pk]),
            self.form_data(name="Produit modifié", quantity="8"),
        )
        self.assertEqual(response.status_code, 302)
        product.refresh_from_db()
        self.assertEqual(product.name, "Produit modifié")
        self.assertEqual(product.quantity, 8)

    def test_invalid_price_is_shown_in_form_without_creating_product(self):
        before = Product.objects.count()
        response = self.client.post(
            reverse("admin:catalog_product_add"), self.form_data(price="pas-un-prix"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("price", response.context["adminform"].form.errors)
        self.assertEqual(Product.objects.count(), before)

    def test_delete_requires_confirmation_then_post(self):
        url = reverse("admin:catalog_product_delete", args=[self.product.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Product.objects.filter(pk=self.product.pk).exists())
        self.assertEqual(self.client.post(url, {"post": "yes"}).status_code, 302)
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())

    def test_search_finds_description_as_well_as_name(self):
        url = reverse("admin:catalog_product_changelist")
        for query in ("Alpha", "clavier"):
            with self.subTest(query=query):
                response = self.client.get(url, {"q": query})
                self.assertEqual(list(response.context["cl"].result_list), [self.product])

    def test_filter_by_availability_and_creation_date(self):
        url = reverse("admin:catalog_product_changelist")
        response = self.client.get(url, {"is_available__exact": "1"})
        self.assertEqual(list(response.context["cl"].result_list), [self.available])
        Product.objects.filter(pk=self.product.pk).update(created_at=timezone.now() - timedelta(days=20))
        response = self.client.get(url, {
            "created_at__gte": (timezone.now() - timedelta(days=1)).isoformat(),
        })
        self.assertEqual(list(response.context["cl"].result_list), [self.available])

    def test_bulk_actions_only_modify_selected_products_and_report_count(self):
        url = reverse("admin:catalog_product_changelist")
        response = self.client.post(url, {
            "action": "mark_available", "_selected_action": [self.product.pk],
        }, follow=True)
        self.product.refresh_from_db()
        self.assertTrue(self.product.is_available)
        self.assertContains(response, "1 produit marqué comme disponible.")
        self.client.post(url, {
            "action": "mark_unavailable", "_selected_action": [self.available.pk],
        })
        self.available.refresh_from_db()
        self.product.refresh_from_db()
        self.assertFalse(self.available.is_available)
        self.assertTrue(self.product.is_available)

    def test_readonly_viewer_cannot_use_change_actions(self):
        viewer = get_user_model().objects.create_user(username="lecteur_catalogue", is_staff=True)
        viewer.user_permissions.add(Permission.objects.get(
            content_type__app_label="catalog", codename="view_product",
        ))
        self.client.force_login(viewer)
        response = self.client.get(reverse("admin:catalog_product_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, '<option value="mark_available">', html=False)
        self.assertEqual(self.client.get(reverse("admin:catalog_product_add")).status_code, 403)
        url = reverse("admin:catalog_product_changelist")
        self.client.post(url, {
            "action": "mark_available", "_selected_action": [self.product.pk],
        })
        self.product.refresh_from_db()
        self.assertFalse(self.product.is_available)


class CatalogDemoCommandTests(TestCase):
    def seed(self, **options):
        output = StringIO()
        call_command("seed_catalog_demo", stdout=output, **options)
        return output.getvalue()

    def test_seed_creates_ten_products_and_crud_group_without_users(self):
        self.seed()
        self.assertEqual(Product.objects.count(), 10)
        self.assertEqual(get_user_model().objects.count(), 0)
        group = Group.objects.get(name="Gestionnaires Catalogue")
        self.assertSetEqual(set(group.permissions.values_list("codename", flat=True)), {
            "view_product", "add_product", "change_product", "delete_product",
        })

    def test_seed_is_idempotent_and_preserves_modified_products(self):
        self.seed()
        product = Product.objects.order_by("pk").first()
        product.price = Decimal("99.00")
        product.quantity = 1
        product.is_available = False
        product.save()
        self.seed()
        self.assertEqual(Product.objects.count(), 10)
        product.refresh_from_db()
        self.assertEqual(product.price, Decimal("99.00"))
        self.assertEqual(product.quantity, 1)
        self.assertFalse(product.is_available)

    def test_manager_is_optional_staff_with_only_product_permissions(self):
        self.seed(create_manager=True, username="gestion_tp", password="GestionTPdemo456!")
        user = get_user_model().objects.get(username="gestion_tp")
        self.assertTrue(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password("GestionTPdemo456!"))
        self.assertSetEqual(user.get_all_permissions(), {
            "catalog.view_product", "catalog.add_product",
            "catalog.change_product", "catalog.delete_product",
        })
        self.client.force_login(user)
        for name in ("admin:catalog_product_changelist", "admin:catalog_product_add"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:auth_user_add")).status_code, 403)

    def test_existing_user_password_and_permissions_are_preserved(self):
        existing = get_user_model().objects.create_user(
            username="gestion_tp", password="OriginalDemo789!", is_staff=False,
        )
        self.seed(create_manager=True, username=existing.username, password="AutreDemo789!")
        existing.refresh_from_db()
        self.assertTrue(existing.check_password("OriginalDemo789!"))
        self.assertFalse(existing.is_staff)
        self.assertFalse(existing.groups.exists())
        self.assertEqual(existing.get_all_permissions(), set())

    def test_missing_or_weak_initial_password_rolls_back_seed(self):
        for options in (
            {"create_manager": True},
            {"create_manager": True, "password": "123"},
            {"password": "GestionTPdemo456!"},
        ):
            with self.subTest(options=options):
                with self.assertRaises(CommandError):
                    self.seed(**options)
                self.assertEqual(Product.objects.count(), 0)
                self.assertFalse(Group.objects.filter(name="Gestionnaires Catalogue").exists())
                self.assertEqual(get_user_model().objects.count(), 0)
