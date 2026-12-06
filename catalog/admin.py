from django.contrib import admin
from django.contrib import messages
from django.utils.translation import ngettext

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "quantity", "created_at", "stock_value")
    list_filter = ("created_at", "is_available")
    search_fields = ("name", "description")
    ordering = ("name",)
    readonly_fields = ("created_at",)
    fieldsets = (
        ("Informations", {"fields": ("name", "description", "price")}),
        ("Stock", {"fields": ("quantity", "is_available")}),
        ("Suivi", {"fields": ("created_at",)}),
    )
    actions = ("mark_available", "mark_unavailable")

    @admin.display(description="Valeur du stock")
    def stock_value(self, obj):
        return obj.price * obj.quantity

    @admin.action(description="Marquer les produits comme disponibles", permissions=["change"])
    def mark_available(self, request, queryset):
        updated = queryset.update(is_available=True)
        self.message_user(
            request,
            ngettext(
                "%d produit marqué comme disponible.",
                "%d produits marqués comme disponibles.",
                updated,
            ) % updated,
            messages.SUCCESS,
        )

    @admin.action(description="Marquer les produits comme indisponibles", permissions=["change"])
    def mark_unavailable(self, request, queryset):
        updated = queryset.update(is_available=False)
        self.message_user(
            request,
            ngettext(
                "%d produit marqué comme indisponible.",
                "%d produits marqués comme indisponibles.",
                updated,
            ) % updated,
            messages.SUCCESS,
        )
