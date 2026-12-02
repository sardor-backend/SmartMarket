from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()


class UserModelAndAuthTest(TestCase):
    def setUp(self):
        self.password = "Parol12345!"
        self.user = User.objects.create_user(
            username="ali_user",
            password=self.password,
            is_active=True,
        )

    def test_user_created_successfully(self):
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(self.user.username, "ali_user")

    def test_password_is_hashed(self):
        self.assertNotEqual(self.user.password, self.password)
        self.assertTrue(self.user.check_password(self.password))

    def test_new_user_is_inactive_by_default_when_false(self):
        inactive_user = User.objects.create_user(
            username="yangi_user",
            password=self.password,
            is_active=False,
        )
        self.assertFalse(inactive_user.is_active)

    def test_login_works_for_active_user(self):
        logged_in = self.client.login(username="ali_user", password=self.password)
        self.assertTrue(logged_in)

    def test_login_fails_for_inactive_user(self):
        User.objects.create_user(
            username="kutayotgan_user",
            password=self.password,
            is_active=False,
        )
        logged_in = self.client.login(username="kutayotgan_user", password=self.password)
        self.assertFalse(logged_in)