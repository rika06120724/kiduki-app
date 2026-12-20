from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from records.detection import judge
from records.dummy_data import FIELDS
from records.models import DetectionResult, Record
from records.services import run_detection, run_detection_safely
from pets.models import Pet

User = get_user_model()

def create_user():
    return User.objects.create_user(
        email="tester@example.com", password="pass12345"
    )


def create_pet(owner, name="ポチ"):
    return Pet.objects.create(name=name, age=12, sex=1, size=2, owner=owner)


def create_record(pet, target_date, features=None):
    """変換後の値（0〜4）から、回答（1〜5）の記録を作る。省略時は全項目正常"""
    features = features or [0] * 7
    answers = {field: value + 1 for field, value in zip(FIELDS, features)}
    return Record.objects.create(pet=pet, target_date=target_date, **answers)


class RunDetectionTest(TestCase):
    def setUp(self):
        self.user = create_user()
        self.pet = create_pet(self.user)

    def test_検知結果が保存される(self):
        record = create_record(self.pet, date(2026, 12, 1))
        result = run_detection(record)
        self.assertEqual(DetectionResult.objects.count(), 1)
        self.assertEqual(result.record, record)

    def test_全項目正常なら変化なしでZは0になる(self):
        record = create_record(self.pet, date(2026, 12, 1))
        result = run_detection(record)
        self.assertFalse(result.is_changed)
        self.assertAlmostEqual(result.z_pacing, 0)

    def test_複数項目が悪ければ変化ありでZは正になる(self):
        record = create_record(self.pet, date(2026, 12, 1), [2, 2, 2, 2, 0, 0, 0])
        result = run_detection(record)
        self.assertTrue(result.is_changed)
        self.assertGreater(result.z_pacing, 0)

    def test_再実行しても検知結果は1件のまま(self):
        record = create_record(self.pet, date(2026, 12, 1))
        run_detection(record)
        run_detection(record)
        self.assertEqual(DetectionResult.objects.count(), 1)

    def test_判定には同じペットの前の日付の記録だけが使われる(self):
        other_pet = create_pet(self.user, name="別の犬")
        create_record(self.pet, date(2026, 12, 1))   # 使われる
        create_record(self.pet, date(2026, 12, 3))   # 後の日付なので使われない
        create_record(other_pet, date(2026, 11, 30)) # 別のペットなので使われない
        today = create_record(self.pet, date(2026, 12, 2))

        with patch("records.services.judge", wraps=judge) as mock_judge:
            run_detection(today)

        past_records = mock_judge.call_args[0][1]
        self.assertEqual([r.target_date for r in past_records], [date(2026, 12, 1)])


class RunDetectionSafelyTest(TestCase):
    def setUp(self):
        user = create_user()
        self.pet = create_pet(user)

    def test_失敗しても例外を出さずNoneを返す(self):
        record = create_record(self.pet, date(2026, 12, 1))
        with patch("records.services.judge", side_effect=RuntimeError("失敗")):
            with self.assertLogs("records.services", level="ERROR"):
                result = run_detection_safely(record)
        self.assertIsNone(result)
        self.assertEqual(DetectionResult.objects.count(), 0)

    def test_成功したときは検知結果を返す(self):
        record = create_record(self.pet, date(2026, 12, 1))
        self.assertIsNotNone(run_detection_safely(record))