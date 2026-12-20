from types import SimpleNamespace

from django.test import SimpleTestCase

from records.dummy_data import FIELDS
from records.features import record_to_features, records_to_features, transform_value


def make_record(**overrides):
    values = {field: 1 for field in FIELDS}
    values.update(overrides)
    return SimpleNamespace(**values)


class TransformValueTest(SimpleTestCase):
    def test_回答1から5が0から4に変換される(self):
        self.assertEqual([transform_value(x) for x in range(1, 6)], [0, 1, 2, 3, 4])

    def test_欠損はエラーになる(self):
        with self.assertRaises(ValueError):
            transform_value(None)

    def test_範囲外はエラーになる(self):
        for bad in (0, 6, -1):
            with self.assertRaises(ValueError):
                transform_value(bad)


class RecordToFeaturesTest(SimpleTestCase):
    def test_7項目がFIELDSの順に変換される(self):
        record = make_record(pacing=1, appetite=5, activity_level=3)
        features = record_to_features(record)
        self.assertEqual(len(features), 7)
        self.assertEqual(features[FIELDS.index("pacing")], 0)
        self.assertEqual(features[FIELDS.index("appetite")], 4)
        self.assertEqual(features[FIELDS.index("activity_level")], 2)

    def test_1項目でも欠損があればエラーになる(self):
        with self.assertRaises(ValueError):
            record_to_features(make_record(toilet=None))

    def test_複数件をまとめて変換できる(self):
        result = records_to_features([make_record(), make_record(pacing=5)])
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0], [0] * 7)
        self.assertEqual(result[1][FIELDS.index("pacing")], 4)