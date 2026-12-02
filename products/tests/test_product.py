from decimal import Decimal
from django.test import TestCase

from custom_auth.models import User
from products.models import Product


class ProductTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="test_owner", password="Password123")
        self.product = Product.objects.create(
            owner=self.owner,
            title="Coca-Cola 1L",
            price=Decimal("12000.00"),
            stock=20,
        )

    def test_product_created(self):
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(self.product.title, "Coca-Cola 1L")
        self.assertEqual(self.product.stock, 20)

    def test_product_stock_update(self):
        self.product.stock -= 5
        self.product.save()
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 15)