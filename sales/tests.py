from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase

from products.models import Product
from sales.models import Sale

User = get_user_model()


class SaleTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="seller",
            password="Parol12345!",
            is_active=True,
        )
        self.product = Product.objects.create(
            name="Non",
            price=Decimal("3000.00"),
            stock=50,
        )

    def test_sale_created(self):
        # Sale modelida qanday maydonlar borligiga qarab moslang (masalan: total_price, user/cashier)
        sale = Sale.objects.create(
            total_price=Decimal("6000.00"),
        )
        self.assertEqual(Sale.objects.count(), 1)
        self.assertEqual(sale.total_price, Decimal("6000.00"))