import calendar

from .models import Record


def get_month_days(pet, year, month):
    """その月の「記録がある日」「検知結果がある日」「変化があった日」を返す"""
    records = Record.objects.filter(
        pet=pet, target_date__year=year, target_date__month=month
    ).select_related("detection_result")

    days_record = []
    days_result = []
    days_changed = []

    for record in records:
        day = record.target_date.day
        days_record.append(day)
        detection_result = getattr(record, "detection_result", None)
        if detection_result is not None:
            days_result.append(day)
            if detection_result.is_changed:
                days_changed.append(day)

    return days_record, days_result, days_changed


def get_adjacent_months(year, month):
    """前月と翌月を、(年, 月) の組で返す"""
    if month == 1:
        prev = (year - 1, 12)
    else:
        prev = (year, month - 1)

    if month == 12:
        next_ = (year + 1, 1)
    else:
        next_ = (year, month + 1)

    return prev, next_


def get_future_days(year, month, today):
    """その月の、今日より後の日（記録できない日）を返す"""
    last_day = calendar.monthrange(year, month)[1]
    if (year, month) > (today.year, today.month):
        return list(range(1, last_day + 1))
    if (year, month) == (today.year, today.month):
        return list(range(today.day + 1, last_day + 1))
    return []


def build_month_weeks(year, month):
    """日曜始まりの、週ごとの日付の一覧を返す（日付がない所は0）"""
    return calendar.Calendar(firstweekday=calendar.SUNDAY).monthdayscalendar(year, month)