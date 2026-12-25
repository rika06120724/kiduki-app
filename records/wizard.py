from datetime import date, datetime

TOTAL_STEPS = 3
STEP_KEY = "record_step"
DATA_KEY = "record_data"
DATE_FORMAT = "%Y-%m-%d"


def parse_date(value):
    """'2026-12-25' 形式の文字列を date に変換する（形式が違えば ValueError）"""
    return datetime.strptime(value, DATE_FORMAT).date()


class RecordWizard:
    """記録入力の途中経過（ステップと入力内容）をセッションに保存する"""

    def __init__(self, session):
        self.session = session

    @property
    def step(self):
        step = self.session.get(STEP_KEY, 1)
        if step not in range(1, TOTAL_STEPS + 1):
            return 1
        return step

    @property
    def is_last_step(self):
        return self.step == TOTAL_STEPS

    @property
    def data(self):
        return dict(self.session.get(DATA_KEY, {}))

    @property
    def target_date(self):
        """セッションに保存された対象日（なければ None）"""
        value = self.session.get(DATA_KEY, {}).get("target_date")
        return parse_date(value) if value else None

    def save_answers(self, cleaned_data):
        """これまでの入力内容に、今のステップの内容を足して保存する"""
        data = self.data
        data.update(cleaned_data)
        if isinstance(data.get("target_date"), date):
            data["target_date"] = data["target_date"].isoformat()
        self.session[DATA_KEY] = data

    def go_next(self):
        self.session[STEP_KEY] = self.step + 1

    def clear(self):
        self.session.pop(STEP_KEY, None)
        self.session.pop(DATA_KEY, None)