from types import SimpleNamespace

from django.test import SimpleTestCase

from records.dummy_data import FIELDS
from records.presenters import build_radar_data


def make_result(**overrides):
    values = {f"z_{field}": 0.0 for field in FIELDS}
    values.update(overrides)
    return SimpleNamespace(**values)


class BuildRadarDataTest(SimpleTestCase):
    def test_ラベルと値が7項目ずつ返る(self):
        labels, values = build_radar_data(make_result())
        self.assertEqual(len(labels), 7)
        self.assertEqual(len(values), 7)

    def test_負のZは0になる(self):
        _, values = build_radar_data(make_result(z_pacing=-1.5))
        self.assertEqual(values[0], 0)

    def test_値は小数第2位に丸められる(self):
        _, values = build_radar_data(make_result(z_pacing=2.698))
        self.assertEqual(values[0], 2.7)

    def test_項目の並びはFIELDSと同じ(self):
        _, values = build_radar_data(make_result(z_appetite=3.0))
        self.assertEqual(values[FIELDS.index("appetite")], 3.0)