from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from pets.models import Pet
from .models import DetectionResult, Record

User = get_user_model()

FIELDS = [
    "pacing",
    "reaction_to_sight",
    "reaction_to_call",
    "night_behavior",
    "activity_level",
    "toilet",
    "appetite",
]
ANSWERS = {field: 3 for field in FIELDS}


def make_pet(owner, name="テスト犬"):
    return Pet.objects.create(owner=owner, name=name, age=10, sex=1, size=1)


def make_record(pet, target_date):
    return Record.objects.create(pet=pet, target_date=target_date, **ANSWERS)


def make_result(record, is_changed=False):
    return DetectionResult.objects.create(
        record=record,
        is_changed=is_changed,
        **{f"z_{field}": 1.0 for field in FIELDS},
    )


class ViewTestBase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="owner@example.com", password="pass12345")
        self.other = User.objects.create_user(email="other@example.com", password="pass12345")
        self.pet = make_pet(self.user)
        self.other_pet = make_pet(self.other, name="他人の犬")
        self.today = timezone.localdate()
        self.client.force_login(self.user)

    def assertRedirectsTo(self, response, url):
        self.assertRedirects(response, url, fetch_redirect_response=False)


class CreateRecordViewTests(ViewTestBase):
    def url(self, pet=None):
        return reverse("records:create", args=[(pet or self.pet).id])

    def post_step(self, target_date=None):
        data = dict(ANSWERS)
        data["target_date"] = str(target_date or self.today)
        return self.client.post(self.url(), data)

    def test_未ログインはログイン画面へ移動する(self):
        self.client.logout()
        response = self.client.get(self.url())
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith(reverse("users:login")))

    def test_他人のペットはマイページへ移動する(self):
        response = self.client.get(self.url(self.other_pet))
        self.assertRedirectsTo(response, reverse("pets:my_page"))

    def test_最初のステップが表示される(self):
        response = self.client.get(self.url())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["step"], 1)

    @patch("records.services.run_detection_safely")
    def test_3ステップを送信すると保存されて結果画面へ移動する(self, mock_detection):
        target_date = self.today
        self.assertRedirectsTo(self.post_step(target_date), self.url())
        self.assertRedirectsTo(self.post_step(target_date), self.url())
        response = self.post_step(target_date)

        self.assertTrue(Record.objects.filter(pet=self.pet, target_date=target_date).exists())
        mock_detection.assert_called_once()
        self.assertRedirectsTo(
            response,
            reverse(
                "records:result",
                args=[self.pet.id, target_date.year, target_date.month, target_date.day],
            ),
        )

    @patch("records.services.run_detection_safely")
    def test_保存後にセッションが消える(self, mock_detection):
        for _ in range(3):
            self.post_step()
        session = self.client.session
        self.assertNotIn("record_step", session)
        self.assertNotIn("record_data", session)

    @patch("records.services.run_detection_safely")
    def test_同じ日をもう一度保存すると上書きされる(self, mock_detection):
        for _ in range(3):
            self.post_step()
        for _ in range(3):
            self.post_step()
        self.assertEqual(Record.objects.filter(pet=self.pet).count(), 1)

    def test_未来の日付を指定するとカレンダーへ戻る(self):
        tomorrow = self.today + timedelta(days=1)
        response = self.client.get(self.url(), {"date": str(tomorrow)})
        self.assertRedirectsTo(
            response,
            reverse("records:calendar", args=[self.pet.id, self.today.year, self.today.month]),
        )

    def test_日付の形式が不正ならカレンダーへ戻る(self):
        response = self.client.get(self.url(), {"date": "abc"})
        self.assertRedirectsTo(
            response,
            reverse("records:calendar", args=[self.pet.id, self.today.year, self.today.month]),
        )


class CalendarViewTests(ViewTestBase):
    def url(self, year, month, pet=None):
        return reverse("records:calendar", args=[(pet or self.pet).id, year, month])

    def test_他人のペットはマイページへ移動する(self):
        response = self.client.get(self.url(2026, 11, self.other_pet))
        self.assertRedirectsTo(response, reverse("pets:my_page"))

    def test_記録のある日と変化のあった日が渡される(self):
        record1 = make_record(self.pet, date(2026, 11, 10))
        make_result(record1, is_changed=False)
        record2 = make_record(self.pet, date(2026, 11, 12))
        make_result(record2, is_changed=True)
        make_record(self.pet, date(2026, 11, 14))  # 検知結果なし

        response = self.client.get(self.url(2026, 11))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(sorted(response.context["list_days_record"]), [10, 12, 14])
        self.assertEqual(sorted(response.context["list_days_result"]), [10, 12])
        self.assertEqual(response.context["list_days_changed"], [12])

    def test_1月の前月は前年の12月(self):
        response = self.client.get(self.url(2026, 1))
        self.assertEqual(response.context["prev_year"], 2025)
        self.assertEqual(response.context["prev_month"], 12)

    def test_12月の翌月は翌年の1月(self):
        response = self.client.get(self.url(2026, 12))
        self.assertEqual(response.context["next_year"], 2027)
        self.assertEqual(response.context["next_month"], 1)

    def test_過去の月には未来の日がない(self):
        response = self.client.get(self.url(2020, 1))
        self.assertEqual(response.context["future_days"], [])

    def test_未来の月は全日が未来の日になる(self):
        response = self.client.get(self.url(2099, 1))
        self.assertEqual(response.context["future_days"], list(range(1, 32)))


class ResultViewTests(ViewTestBase):
    def url(self, d, pet=None):
        return reverse("records:result", args=[(pet or self.pet).id, d.year, d.month, d.day])

    def test_他人のペットはマイページへ移動する(self):
        response = self.client.get(self.url(date(2026, 11, 10), self.other_pet))
        self.assertRedirectsTo(response, reverse("pets:my_page"))

    def test_存在しない日付は404になる(self):
        url = reverse("records:result", args=[self.pet.id, 2026, 2, 30])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_検知結果がない日はカレンダーへ戻る(self):
        d = date(2026, 11, 10)
        make_record(self.pet, d)
        response = self.client.get(self.url(d))
        self.assertRedirectsTo(response, reverse("records:calendar", args=[self.pet.id, 2026, 11]))

    def test_検知結果がある日は結果画面が表示される(self):
        d = date(2026, 11, 10)
        record = make_record(self.pet, d)
        make_result(record, is_changed=True)

        response = self.client.get(self.url(d))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["detection_result"].is_changed)
        self.assertEqual(len(response.context["breakdown"]), 7)
        notes = {item["label"]: item["note"] for item in response.context["breakdown"]}
        self.assertEqual(notes["食欲"], "")
        self.assertNotEqual(notes["徘徊"], "")


class LatestResultViewTests(ViewTestBase):
    def url(self, pet=None):
        return reverse("records:latest_result", args=[(pet or self.pet).id])

    def test_他人のペットはマイページへ移動する(self):
        response = self.client.get(self.url(self.other_pet))
        self.assertRedirectsTo(response, reverse("pets:my_page"))

    def test_検知結果がないときはマイページへ戻る(self):
        response = self.client.get(self.url())
        self.assertRedirectsTo(response, reverse("pets:my_page"))

    def test_最新の検知結果の画面へ移動する(self):
        make_result(make_record(self.pet, date(2026, 11, 5)))
        make_result(make_record(self.pet, date(2026, 11, 20)))

        response = self.client.get(self.url())

        self.assertRedirectsTo(
            response, reverse("records:result", args=[self.pet.id, 2026, 11, 20])
        )
