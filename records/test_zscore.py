from django.test import SimpleTestCase

from records.dummy_data import FIELDS
from records.training_data import build_training_data
from records.zscore import MAD_FLOOR, MAD_SCALE, calc_z_short


class CalcZShortTest(SimpleTestCase):
    def test_中央値と同じ値ならゼロになる(self):
        rows = [[0] * 7, [4] * 7, [0] * 7, [4] * 7, [2] * 7]  # 中央値2、MAD2
        z = calc_z_short([2] * 7, rows)
        self.assertEqual(set(z.keys()), set(FIELDS))
        for value in z.values():
            self.assertAlmostEqual(value, 0)

    def test_MADが0_5以上のときはMADで割る(self):
        rows = [[0] * 7, [4] * 7, [0] * 7, [4] * 7, [2] * 7]  # 中央値2、MAD2
        z = calc_z_short([4] * 7, rows)
        expected = (4 - 2) / (2 * MAD_SCALE)
        for value in z.values():
            self.assertAlmostEqual(value, expected)

    def test_MADが0のときは下限が使われる(self):
        rows = [[1] * 7, [1] * 7, [2] * 7]  # 中央値1、MAD0
        z = calc_z_short([3] * 7, rows)
        expected = (3 - 1) / (MAD_FLOOR * MAD_SCALE)
        for value in z.values():
            self.assertAlmostEqual(value, expected)

    def test_中央値より低ければ負になる(self):
        rows = [[2] * 7, [2] * 7, [2] * 7]
        z = calc_z_short([0] * 7, rows)
        for value in z.values():
            self.assertLess(value, 0)

    def test_実データ0件でも疑似データを基準に計算できる(self):
        rows = build_training_data([])
        z = calc_z_short([0] * 7, rows)
        for value in z.values():
            self.assertAlmostEqual(value, 0)
        z_bad = calc_z_short([2, 0, 0, 0, 0, 0, 0], rows)
        self.assertGreater(z_bad[FIELDS[0]], 0)