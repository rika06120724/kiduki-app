from types import SimpleNamespace

from django.test import SimpleTestCase

from records.dummy_data import FIELDS
from records.training_data import TRAINING_SIZE, build_training_data


def make_record(answer=1):
    return SimpleNamespace(**{field: answer for field in FIELDS})


class BuildTrainingDataTest(SimpleTestCase):
    def test_実データが0件なら疑似データだけで300件になる(self):
        rows = build_training_data([])
        self.assertEqual(len(rows), TRAINING_SIZE)

    def test_実データn件と疑似データ_300_n件で合計300件になる(self):
        rows = build_training_data([make_record() for _ in range(10)])
        self.assertEqual(len(rows), TRAINING_SIZE)

    def test_実データは変換されて先頭に入る(self):
        rows = build_training_data([make_record(answer=3), make_record(answer=5)])
        self.assertEqual(rows[0], [2] * 7)
        self.assertEqual(rows[1], [4] * 7)

    def test_各行は7項目で値は0から4(self):
        rows = build_training_data([make_record(answer=2)])
        for row in rows:
            self.assertEqual(len(row), 7)
            for value in row:
                self.assertGreaterEqual(value, 0)
                self.assertLessEqual(value, 4)

    def test_実データが300件以上なら疑似データは入らない(self):
        rows = build_training_data([make_record() for _ in range(305)])
        self.assertEqual(len(rows), 305)

    def test_同じ入力なら同じ結果になる(self):
        records = [make_record(answer=2) for _ in range(5)]
        self.assertEqual(build_training_data(records), build_training_data(records))