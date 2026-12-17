import random

FIELDS = [
    "pacing", "reaction_to_sight", "reaction_to_call", "night_behavior",
    "activity_level", "toilet", "appetite",
]

# 度数分布（Haake et al. 2024 から導出した値）
PROBS = [0.747, 0.224, 0.0259, 0.0030, 0.00035]


def generate_dummy_records(count=300, seed=42, probs=PROBS):
    """正常な犬の疑似データを返す（DBには保存しない）。
    値は変換後の空間（x - 1 済み。0=正常、大きいほど異常）。"""
    rng = random.Random(seed)
    return [
        {field: rng.choices(range(len(probs)), weights=probs)[0] for field in FIELDS}
        for _ in range(count)
    ]