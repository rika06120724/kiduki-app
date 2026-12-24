from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Pet

User = get_user_model()


class EditPetTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com", password="pass12345"
        )
        self.other = User.objects.create_user(
            email="other@example.com", password="pass12345"
        )
        self.pet = Pet.objects.create(
            owner=self.owner, name="ポチ", age=5, sex=1, size=2
        )
        self.url = reverse("pets:edit", args=[self.pet.id])
        self.data = {"name": "ハチ", "age": 6, "sex": 1, "size": 3}

    def test_編集画面に今の名前が入っている(self):
        self.client.force_login(self.owner)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ポチ")

    def test_持ち主は修正できる(self):
        self.client.force_login(self.owner)
        response = self.client.post(self.url, self.data)
        self.assertRedirects(response, reverse("pets:my_page"))
        self.pet.refresh_from_db()
        self.assertEqual(self.pet.name, "ハチ")
        self.assertEqual(self.pet.age, 6)

    def test_持ち主以外は修正できない(self):
        self.client.force_login(self.other)
        response = self.client.post(self.url, self.data)
        self.assertRedirects(response, reverse("pets:my_page"))
        self.pet.refresh_from_db()
        self.assertEqual(self.pet.name, "ポチ")