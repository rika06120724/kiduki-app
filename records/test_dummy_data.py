from django.test import SimpleTestCase

from records.dummy_data import FIELDS, generate_dummy_records


class GenerateDummyRecordsTest(SimpleTestCase):
    """疑似データ生成関数のテスト（DBを使わない）"""

    def test_件数が指定どおりになる(self):
        self.assertEqual(len(generate_dummy_records()), 300)  # 既定は300件
        self.assertEqual(len(generate_dummy_records(count=50)), 50)

    def test_全項目が含まれる(self):
        record = generate_dummy_records(count=1)[0]
        self.assertEqual(set(record.keys()), set(FIELDS))

    def test_値は0から4の整数(self):
        for record in generate_dummy_records(count=1000):
            for value in record.values():
                self.assertIsInstance(value, int)
                self.assertGreaterEqual(value, 0)
                self.assertLessEqual(value, 4)

    def test_同じseedなら同じ結果になる(self):
        self.assertEqual(
            generate_dummy_records(seed=1),
            generate_dummy_records(seed=1),
        )

    def test_seedが違えば結果も変わる(self):
        self.assertNotEqual(
            generate_dummy_records(seed=1),
            generate_dummy_records(seed=2),
        )

    def test_度数分布が文献から導出した値に近い(self):
        data = generate_dummy_records(count=3000)
        values = [v for record in data for v in record.values()]
        # P(0) = 0.747 に近い
        zero_ratio = values.count(0) / len(values)
        self.assertAlmostEqual(zero_ratio, 0.747, delta=0.02)
        # 全項目0の行は約13%（0.747の7乗）
        all_zero = sum(all(v == 0 for v in r.values()) for r in data) / len(data)
        self.assertAlmostEqual(all_zero, 0.13, delta=0.02)