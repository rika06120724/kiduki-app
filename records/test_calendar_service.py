from datetime import date

from django.test import SimpleTestCase

from .calendar_service import build_month_weeks, get_adjacent_months, get_future_days


class GetAdjacentMonthsTests(SimpleTestCase):
    def test_通常の月(self):
        self.assertEqual(get_adjacent_months(2026, 6), ((2026, 5), (2026, 7)))

    def test_1月の前月は前年の12月(self):
        self.assertEqual(get_adjacent_months(2026, 1), ((2025, 12), (2026, 2)))

    def test_12月の翌月は翌年の1月(self):
        self.assertEqual(get_adjacent_months(2026, 12), ((2026, 11), (2027, 1)))


class GetFutureDaysTests(SimpleTestCase):
    def test_過去の月は空(self):
        self.assertEqual(get_future_days(2026, 1, date(2026, 6, 15)), [])

    def test_今月は今日より後の日(self):
        self.assertEqual(get_future_days(2026, 6, date(2026, 6, 28)), [29, 30])

    def test_今月の最終日は空(self):
        self.assertEqual(get_future_days(2026, 6, date(2026, 6, 30)), [])

    def test_未来の月は全日(self):
        self.assertEqual(get_future_days(2026, 7, date(2026, 6, 15)), list(range(1, 32)))


class BuildMonthWeeksTests(SimpleTestCase):
    def test_日曜始まりで並ぶ(self):
        weeks = build_month_weeks(2026, 12)
        # 2026年12月1日は火曜日
        self.assertEqual(weeks[0], [0, 0, 1, 2, 3, 4, 5])