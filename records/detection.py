from dataclasses import dataclass

from sklearn.ensemble import IsolationForest

from records.features import record_to_features
from records.training_data import build_training_data

CONTAMINATION = 0.05  # 実験で決めた値（安定範囲 0.02〜0.08 の中央）


@dataclass(frozen=True)
class JudgeResult:
    is_changed: bool  # 変化あり（IFが異常と判定）
    score: float      # score_samples の値。小さいほど珍しい（異常寄り）


def judge(today_record, past_records, seed=42):
    """今日の記録が、その子の普段と比べて珍しいかを判定する。
    past_records には、今日より前の記録を渡す（今日の分は含めない）。"""
    training = build_training_data(past_records, seed=seed)
    model = IsolationForest(contamination=CONTAMINATION, random_state=seed)
    model.fit(training)

    row = [record_to_features(today_record)]
    return JudgeResult(
        is_changed=bool(model.predict(row)[0] == -1),
        score=float(model.score_samples(row)[0]),
    )