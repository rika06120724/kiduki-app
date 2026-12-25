import logging

from records.detection import judge
from records.features import record_to_features
from records.models import DetectionResult, Record
from records.training_data import build_training_data
from records.wizard import parse_date
from records.zscore import calc_z_short

logger = logging.getLogger(__name__)


def run_detection(record):
    """記録1件について、判定とZ_短期の計算を行い、DetectionResult に保存する。
    同じ記録で再実行したときは、結果を上書きする。"""
    # 同じペットの、この記録より前の日付の記録だけを使う
    past_records = list(
        Record.objects.filter(pet=record.pet, target_date__lt=record.target_date)
        .order_by("target_date")
    )

    result = judge(record, past_records)
    training_rows = build_training_data(past_records)
    z_scores = calc_z_short(record_to_features(record), training_rows)

    detection_result, _ = DetectionResult.objects.update_or_create(
        record=record,
        defaults={
            "is_changed": result.is_changed,
            **{f"z_{field}": value for field, value in z_scores.items()},
        },
    )
    return detection_result


def run_detection_safely(record):
    """検知に失敗しても、記録の保存は成功させるための入口。
    失敗したときは、ログに残して None を返す。"""
    try:
        return run_detection(record)
    except Exception:
        logger.exception("検知処理に失敗しました: record_id=%s", record.pk)
        return None


def save_record(pet, record_data):
    """記録を保存し（同じ日は上書き）、検知まで行う。保存した Record を返す"""
    data = dict(record_data)
    target_date = parse_date(data.pop("target_date"))
    record, _ = Record.objects.update_or_create(
        pet=pet,
        target_date=target_date,
        defaults=data,
    )
    # 検知に失敗しても、記録の保存は成功させる
    run_detection_safely(record)
    return record
