from datetime import date

from django.test import SimpleTestCase

from .wizard import RecordWizard, parse_date


class ParseDateTests(SimpleTestCase):
    def test_文字列を日付に変換できる(self):
        self.assertEqual(parse_date("2026-12-25"), date(2026, 12, 25))

    def test_形式が違うとValueErrorになる(self):
        with self.assertRaises(ValueError):
            parse_date("abc")


class RecordWizardTests(SimpleTestCase):
    def test_最初のステップは1(self):
        self.assertEqual(RecordWizard({}).step, 1)

    def test_範囲外のステップは1に戻る(self):
        self.assertEqual(RecordWizard({"record_step": 9}).step, 1)

    def test_次のステップへ進む(self):
        session = {"record_step": 1}
        RecordWizard(session).go_next()
        self.assertEqual(session["record_step"], 2)

    def test_最終ステップを判定できる(self):
        self.assertTrue(RecordWizard({"record_step": 3}).is_last_step)
        self.assertFalse(RecordWizard({"record_step": 2}).is_last_step)

    def test_回答が足されていき日付は文字列で保存される(self):
        session = {}
        wizard = RecordWizard(session)
        wizard.save_answers({"target_date": date(2026, 12, 25), "pacing": 3})
        wizard.save_answers({"toilet": 2})
        self.assertEqual(
            session["record_data"],
            {"target_date": "2026-12-25", "pacing": 3, "toilet": 2},
        )

    def test_保存した対象日を取り出せる(self):
        session = {"record_data": {"target_date": "2026-12-25"}}
        self.assertEqual(RecordWizard(session).target_date, date(2026, 12, 25))

    def test_対象日がなければNoneになる(self):
        self.assertIsNone(RecordWizard({}).target_date)

    def test_クリアで消える(self):
        session = {"record_step": 2, "record_data": {"pacing": 3}}
        RecordWizard(session).clear()
        self.assertEqual(session, {})
