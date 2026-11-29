from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from custom_auth.models import Role, ShopProfile

User = get_user_model()


class UserTests(APITestCase):
    fixtures = []
    def setUp(self):
        self.owner = User.objects.create_user(username='sardor_2026', password='20272028asd', role=Role.OWNER)
        self.login_url = reverse('custom_auth:api_login')


    def test_user_login(self):
        data = {
            'username': 'sardor_2026',
            'password': '20272028asd'
        }
        response = self.client.post(self.login_url, data, format = 'json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        #self.assertIn('access', list(response.data()))

    def test_user_login_wrong(self):
        data = {
            'username': 'sardor_2026',
            'password': 'xato_parol'
        }
        response = self.client.post(self.login_url, data, format = 'json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

