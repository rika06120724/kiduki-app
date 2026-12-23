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

# 項目ごとの注記（ここにない項目は、注記なし）
EARLY_NOTE = "認知機能低下の早期に現れやすい項目です"
LATE_NOTE = "進行した段階で現れやすい項目です"
FIELD_NOTES = {
    "pacing": LATE_NOTE,
    "reaction_to_sight": EARLY_NOTE,
    "reaction_to_call": EARLY_NOTE,
    "activity_level": EARLY_NOTE,
    "toilet": LATE_NOTE,
}


def build_breakdown(detection_result):
    """Zが0より大きい項目を、大きい順に並べて返す。"""
    items = []
    for field in FIELDS:
        z = getattr(detection_result, f"z_{field}")
        if z is not None and z > 0:
            items.append(
                {
                    "label": FIELD_LABELS[field],
                    "z": z,
                    "note": FIELD_NOTES.get(field, ""),
                }
            )
    items.sort(key=lambda item: item["z"], reverse=True)
    return items