from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Pet

User = get_user_model()


class SettingsViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="owner@example.com", password="pass12345")
        self.url = reverse("pets:settings")

    def test_未ログインはログイン画面へ移動する(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("users:login")))

    def test_ペットがいれば名前とカレンダーへのリンクが表示される(self):
        pet = Pet.objects.create(owner=self.user, name="テスト犬", age=10, sex=1, size=1)
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        today = timezone.localdate()
        self.assertContains(response, "テスト犬")
        self.assertContains(
            response, reverse("records:calendar", args=[pet.id, today.year, today.month])
        )

    def test_ペットがいなければ登録への案内が表示される(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("pets:register"))
