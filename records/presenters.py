from records.dummy_data import FIELDS

# 項目名と、画面に出すラベル（FIELDS と同じ順）
FIELD_LABELS = {
    "pacing": "徘徊",
    "reaction_to_sight": "姿への反応",
    "reaction_to_call": "名前への反応",
    "night_behavior": "夜間の様子",
    "activity_level": "活動量",
    "toilet": "トイレ",
    "appetite": "食欲",
}


def build_radar_data(detection_result):
    """レーダーチャート用のラベルと値を返す。
    Zが負（普段より良い方向）の項目は、0として表示する。"""
    labels = [FIELD_LABELS[field] for field in FIELDS]
    values = [
        round(max(getattr(detection_result, f"z_{field}"), 0), 2) for field in FIELDS
    ]
    return labels, values