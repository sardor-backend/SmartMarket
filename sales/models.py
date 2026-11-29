from django.db import models
from django.db.models import Q
from django.contrib.auth import get_user_model
from custom_auth.models import ShopProfile
from products.models import Product

User = get_user_model()


class Sale(models.Model):
    shop = models.ForeignKey(
        ShopProfile,
        on_delete=models.CASCADE,
        related_name='sales',
        db_index=True,
        verbose_name="Do'kon"
    )
    cashier = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='sales',
        verbose_name="Kassir / Sotuvchi"
    )
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Jami tushum")
    profit = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Sof foyda")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True, verbose_name="Sotilgan vaqt")
    is_returned = models.BooleanField(default=False, verbose_name="Qaytarilganmi")

    class Meta:
        verbose_name = "Savdo (Chek)"
        verbose_name_plural = "Savdolar (Cheklar)"
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(condition=Q(total_amount__gte=0), name='sale_total_amount_gte_0'),
        ]

    def __str__(self):
        return f"Chek #{self.id} — {self.total_amount} so'm ({self.shop.name})"


class SaleItem(models.Model):
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items', verbose_name="Chek")
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='sale_items',
        db_index=True,
        verbose_name="Mahsulot"
    )
    quantity = models.DecimalField(max_digits=10, decimal_places=3, verbose_name="Sotilgan miqdor")
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Sotish paytidagi narx")
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Sotish paytidagi tannarx")

    class Meta:
        verbose_name = "Chek mahsuloti"
        verbose_name_plural = "Chek mahsulotlari"
        constraints = [
            models.CheckConstraint(condition=Q(quantity__gt=0), name='sale_item_quantity_gt_0'),
            models.CheckConstraint(condition=Q(price__gte=0), name='sale_item_price_gte_0'),
            models.CheckConstraint(condition=Q(cost_price__gte=0), name='sale_item_cost_price_gte_0'),
        ]

    def __str__(self):
        return f"{self.product.title} x {self.quantity}"