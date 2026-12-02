from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class DashboardTests(TestCase):
    def setUp(self):
        self.password = "Parol12345!"
        self.user = User.objects.create_user(
            username="cashier",
            password=self.password,
            is_active=True,
        )

    def test_dashboard_requires_login(self):
        url = reverse("custom_auth:profile_settings")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

    def test_dashboard_opens_for_logged_in_user(self):
        self.client.login(username="cashier", password=self.password)
        url = reverse("dashboard:cashier_dashboard")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)