from types import SimpleNamespace

from django.test import SimpleTestCase

from .presenters import build_breakdown


def make_result(**kwargs):
    base = dict(
        z_pacing=0.0,
        z_reaction_to_sight=0.0,
        z_reaction_to_call=0.0,
        z_night_behavior=0.0,
        z_activity_level=0.0,
        z_toilet=0.0,
        z_appetite=0.0,
    )
    base.update(kwargs)
    return SimpleNamespace(**base)


class BuildBreakdownTests(SimpleTestCase):
    def test_Zが0以下の項目は含まれない(self):
        result = make_result(z_pacing=-1.3, z_appetite=0.0)
        self.assertEqual(build_breakdown(result), [])

    def test_Zが大きい順に並ぶ(self):
        result = make_result(z_toilet=1.3, z_reaction_to_sight=2.7)
        labels = [item["label"] for item in build_breakdown(result)]
        self.assertEqual(labels, ["姿への反応", "トイレ"])

    def test_早期の項目と進行した段階の項目で注記が違う(self):
        result = make_result(z_activity_level=1.3, z_pacing=1.3)
        notes = {item["label"]: item["note"] for item in build_breakdown(result)}
        self.assertEqual(notes["活動量"], "認知機能低下の早期に現れやすい項目です")
        self.assertEqual(notes["徘徊"], "進行した段階で現れやすい項目です")

    def test_夜間の様子と食欲には注記がない(self):
        result = make_result(z_night_behavior=1.3, z_appetite=1.3)
        notes = [item["note"] for item in build_breakdown(result)]
        self.assertEqual(notes, ["", ""])