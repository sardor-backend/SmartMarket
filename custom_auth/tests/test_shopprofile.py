# custom_auth/tests/test_shopprofile.py
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from custom_auth.models import ShopProfile

User = get_user_model()


class ShopProfileTests(TestCase):
    def setUp(self):
        self.password = "Parol12345!"
        self.user = User.objects.create_user(
            username="shop_owner",
            password=self.password,
            is_active=True,
        )
        self.client.login(username="shop_owner", password=self.password)
        self.shop = ShopProfile.objects.create(
            owner=self.user,
            name="Test Shop",
        )

    def test_shopprofile_created(self):
        self.assertEqual(ShopProfile.objects.count(), 1)
        self.assertEqual(self.shop.owner, self.user)

    def test_shopprofile_delete(self):
        url = reverse("custom_auth:shop_delete", kwargs={"shop_id": self.shop.id})
        response = self.client.post(url)
        self.assertIn(response.status_code, (200, 302))
        self.assertFalse(ShopProfile.objects.filter(id=self.shop.id).exists())