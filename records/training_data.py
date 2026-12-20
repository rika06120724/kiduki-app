from records.dummy_data import FIELDS, generate_dummy_records
from records.features import records_to_features

TRAINING_SIZE = 300  # 学習データの合計件数（実データ + 疑似データ）


def build_training_data(real_records, size=TRAINING_SIZE, seed=42):
    """IsolationForest の学習データを組み立てる。

    実データ n 件 + 疑似データ (size - n) 件。
    実データが size 件以上ある場合は、実データをすべて使い、疑似データは0件にする。
    返り値は、7項目の数値のリスト（1行 = 1日分）。
    """
    real_rows = records_to_features(real_records)
    dummy_count = max(0, size - len(real_rows))
    dummy_rows = [
        [record[field] for field in FIELDS]
        for record in generate_dummy_records(count=dummy_count, seed=seed)
    ]
    return real_rows + dummy_rows