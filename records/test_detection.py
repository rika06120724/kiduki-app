from types import SimpleNamespace

from django.test import SimpleTestCase

from records.dummy_data import FIELDS
from records.detection import judge


def make_record(features):
    """変換後の値（0〜4）から、回答（1〜5）の記録を作る"""
    return SimpleNamespace(**{f: v + 1 for f, v in zip(FIELDS, features)})


class JudgeTest(SimpleTestCase):
    """実データ0件（疑似データだけ）での判定。値は検証メモの実験結果に基づく"""

    def test_全項目正常なら鳴らない(self):
        result = judge(make_record([0, 0, 0, 0, 0, 0, 0]), [])
        self.assertFalse(result.is_changed)

    def test_複数項目が悪ければ鳴る(self):
        result = judge(make_record([2, 2, 2, 2, 0, 0, 0]), [])
        self.assertTrue(result.is_changed)

    def test_早期3項目が揃って悪ければ鳴る(self):
        result = judge(make_record([0, 2, 2, 0, 2, 0, 0]), [])
        self.assertTrue(result.is_changed)

    def test_悪い記録のほうがスコアが低い(self):
        normal = judge(make_record([0] * 7), [])
        bad = judge(make_record([2, 2, 2, 2, 0, 0, 0]), [])
        self.assertLess(bad.score, normal.score)

    def test_同じ入力なら同じ結果になる(self):
        record = make_record([2, 2, 2, 2, 0, 0, 0])
        self.assertEqual(judge(record, []), judge(record, []))