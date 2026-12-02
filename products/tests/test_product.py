from decimal import Decimal
from django.contrib.auth import get_user_model
from django.test import TestCase

from custom_auth.models import ShopProfile
from products.models import Category, Product, Unit

User = get_user_model()


class ProductTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner_user",
            password="Parol12345!",
            is_active=True,
        )
        self.shop = ShopProfile.objects.create(
            owner=self.owner,
            name="Smart Market",
        )
        self.category = Category.objects.create(
            shop=self.shop,
            owner=self.owner,
            name="Ichimliklar",
        )
        self.product = Product.objects.create(
            shop=self.shop,
            owner=self.owner,
            category=self.category,
            title="Coca-Cola 1L",
            price=Decimal("12000.00"),
            cost_price=Decimal("9000.00"),
            stock=Decimal("20.000"),
            unit=Unit.DONA,
        )

    def test_product_created(self):
        self.assertEqual(Product.objects.count(), 1)
        self.assertEqual(self.product.title, "Coca-Cola 1L")
        self.assertEqual(self.product.stock, Decimal("20.000"))

    def test_product_stock_update(self):
        self.product.stock -= Decimal("5.000")
        self.product.save()
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, Decimal("15.000"))

    def test_category_created(self):
        self.assertEqual(Category.objects.count(), 1)
        self.assertEqual(self.category.name, "Ichimliklar")