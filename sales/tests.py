from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase

from custom_auth.models import ShopProfile
from products.models import Product, Unit
from sales.models import Sale, SaleItem

User = get_user_model()


class SaleTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner_sale",
            password="Parol12345!",
            is_active=True,
        )
        self.cashier = User.objects.create_user(
            username="cashier_sale",
            password="Parol12345!",
            is_active=True,
        )
        self.shop = ShopProfile.objects.create(
            owner=self.owner,
            name="Test Do'kon",
        )
        self.product = Product.objects.create(
            shop=self.shop,
            owner=self.owner,
            title="Non",
            price=Decimal("3000.00"),
            cost_price=Decimal("2000.00"),
            stock=Decimal("50.000"),
            unit=Unit.DONA,
        )

    def test_sale_and_sale_item_created(self):
        qty = Decimal("2.000")
        total_amount = self.product.price * qty
        profit = (self.product.price - self.product.cost_price) * qty

        sale = Sale.objects.create(
            shop=self.shop,
            cashier=self.cashier,
            total_amount=total_amount,
            profit=profit,
        )
        item = SaleItem.objects.create(
            sale=sale,
            product=self.product,
            quantity=qty,
            price=self.product.price,
            cost_price=self.product.cost_price,
        )

        self.assertEqual(Sale.objects.count(), 1)
        self.assertEqual(SaleItem.objects.count(), 1)
        self.assertEqual(sale.total_amount, Decimal("6000.00"))
        self.assertEqual(sale.profit, Decimal("2000.00"))
        self.assertEqual(item.product.title, "Non")