from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class LogoutTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="logout@example.com", password="pass12345!"
        )

    def test_設定画面にログアウトのボタンがある(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("pets:settings"))
        self.assertContains(response, reverse("users:logout"))
        self.assertContains(response, "ログアウト")

    def test_アカウント画面にはログアウトのボタンがない(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("pets:account"))
        self.assertNotContains(response, reverse("users:logout"))

    def test_ログアウトするとTOPに移動し再びログインが必要になる(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("users:logout"))
        self.assertRedirects(response, reverse("pages:index"))
        response = self.client.get(reverse("pets:account"))
        self.assertEqual(response.status_code, 302)
