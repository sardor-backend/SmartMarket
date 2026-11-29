from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from custom_auth.models import Role, ShopProfile

User = get_user_model()


class ShopProfileTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='sardor_2026', password='20272028asd', role=Role.OWNER)
        self.login_url = reverse('custom_auth:api_login')
        self.shop = ShopProfile.objects.create(
            owner=self.owner,
            name='Namuna',
            shop_address='Toshkent'
        )
        self.url = reverse('custom_auth:shop_delete')




    def test_shopprofile_delete(self):
        response = self.client.delete(self.url, shop_id=self.shop.id)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
