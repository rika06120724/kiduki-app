import statistics

from records.dummy_data import FIELDS

MAD_SCALE = 1.4826  # MAD を標準偏差の目安に直す係数
MAD_FLOOR = 0.5     # 5件法では MAD=0 になりやすいため、下限を置く


def calc_z_short(today_features, training_rows):
    """今日の記録が、学習データの中央値からどれだけ離れているかを、項目ごとに返す。

    today_features: 今日の記録の変換後の値（7項目、FIELDS の順）
    training_rows: IFの学習データ（変換後の値のリスト）
    返り値: {項目名: Zスコア}。正の値ほど悪い方向（0=正常、大きいほど異常）
    """
    z_scores = {}
    for i, field in enumerate(FIELDS):
        column = [row[i] for row in training_rows]
        median = statistics.median(column)
        mad = statistics.median([abs(value - median) for value in column])
        z_scores[field] = (today_features[i] - median) / (max(mad, MAD_FLOOR) * MAD_SCALE)
    return z_scores