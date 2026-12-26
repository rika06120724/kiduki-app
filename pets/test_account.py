from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="owner@example.com", password="pass12345")
        self.url = reverse("pets:account")

    def test_未ログインはログイン画面へ移動する(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("users:login")))

    def test_メールアドレスが表示される(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        self.assertContains(response, "owner@example.com")

    def test_パスワードは表示されない(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        self.assertNotContains(response, "pass12345")
        self.assertNotContains(response, self.user.password)
