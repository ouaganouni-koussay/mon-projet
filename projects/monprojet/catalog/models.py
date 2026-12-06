from django.db import models


class Product(models.Model):
    name = models.CharField("nom", max_length=100)
    description = models.TextField("description", blank=True)
    price = models.DecimalField("prix", max_digits=10, decimal_places=2)
    quantity = models.IntegerField("quantité")
    is_available = models.BooleanField("disponible", default=False)
    created_at = models.DateTimeField("date de création", auto_now_add=True)

    class Meta:
        verbose_name = "produit"
        verbose_name_plural = "produits"

    def __str__(self):
        return self.name
