from records.dummy_data import FIELDS

MIN_ANSWER = 1
MAX_ANSWER = 5


def transform_value(answer):
    """回答（1〜5）を、0〜4に変換する（0=正常、大きいほど異常）。
    欠損や範囲外の値は補正せず、エラーにする。"""
    if answer is None:
        raise ValueError("欠損値は変換できません")
    if not MIN_ANSWER <= answer <= MAX_ANSWER:
        raise ValueError(f"回答は{MIN_ANSWER}〜{MAX_ANSWER}の範囲で指定してください: {answer}")
    return answer - 1


def record_to_features(record):
    """Record 1件を、7項目の数値のリストに変換する。
    順番は dummy_data.FIELDS と同じ。"""
    return [transform_value(getattr(record, field)) for field in FIELDS]


def records_to_features(records):
    """Record の複数件を、数値のリストのリストに変換する。"""
    return [record_to_features(record) for record in records]