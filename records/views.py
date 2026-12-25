from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from pets.models import Pet

from .calendar_service import (
    build_month_weeks,
    get_adjacent_months,
    get_future_days,
    get_month_days,
)
from .forms import RecordFormStep1, RecordFormStep2, RecordFormStep3
from .models import Record
from .presenters import build_breakdown, build_radar_data
from .services import save_record
from .wizard import TOTAL_STEPS, RecordWizard, parse_date


# ステップとフォームクラスの対応
STEP_FORMS = {
    1: RecordFormStep1,
    2: RecordFormStep2,
    3: RecordFormStep3,
}


@login_required(login_url="users:login")
def create_record(request, pet_id):
    """ペット記録作成ビュー（複数ステップ）"""
    pet = get_object_or_404(Pet, id=pet_id)

    # 権限チェック
    if pet.owner != request.user:
        return redirect("pets:my_page")

    wizard = RecordWizard(request.session)
    step = wizard.step
    form_class = STEP_FORMS[step]
    today = timezone.localdate()
    target_date = today

    if request.method == "POST":
        form = form_class(request.POST)

        if form.is_valid():
            wizard.save_answers(form.cleaned_data)

            if not wizard.is_last_step:
                wizard.go_next()
                return redirect("records:create", pet_id=pet_id)

            # 最終ステップ：全データをまとめて保存
            record = save_record(pet, wizard.data)
            wizard.clear()

            messages.success(request, "記録を保存しました")
            d = record.target_date
            return redirect(
                "records:result",
                pet_id=pet_id,
                year=d.year,
                month=d.month,
                day=d.day,
            )
    else:
        date_param = request.GET.get("date")

        if date_param and step == 1:
            try:
                target_date = parse_date(date_param)
            except ValueError:
                messages.error(request, "日付の形式が正しくありません")
                return redirect(
                    "records:calendar", pet_id=pet_id, year=today.year, month=today.month
                )

            if target_date > today:
                messages.error(request, "未来の日付は選択できません")
                return redirect(
                    "records:calendar", pet_id=pet_id, year=today.year, month=today.month
                )

            form = form_class(initial={"target_date": target_date})

        else:
            saved_date = wizard.target_date
            if saved_date:
                target_date = saved_date

            if step == 1:
                form = form_class(initial={"target_date": target_date})
            else:
                form = form_class()

    context = {
        "form": form,
        "pet": pet,
        "step": step,
        "total_steps": TOTAL_STEPS,
        "today": target_date,
    }

    return render(request, "records/record_form.html", context)


@login_required(login_url="users:login")
def show_calendar(request, pet_id, year, month):
    """カレンダー機能"""
    pet = get_object_or_404(Pet, id=pet_id)

    # 権限チェック
    if pet.owner != request.user:
        return redirect("pets:my_page")

    days_record, days_result, days_changed = get_month_days(pet, year, month)
    (prev_year, prev_month), (next_year, next_month) = get_adjacent_months(year, month)

    context = {
        "cal": build_month_weeks(year, month),
        "pet": pet,
        "year": year,
        "month": month,
        "prev_year": prev_year,
        "prev_month": prev_month,
        "next_year": next_year,
        "next_month": next_month,
        "future_days": get_future_days(year, month, timezone.localdate()),
        "list_days_record": days_record,
        "list_days_result": days_result,
        "list_days_changed": days_changed,
    }

    return render(request, "records/calendar.html", context)


@login_required(login_url="users:login")
def show_result(request, pet_id, year, month, day):
    """検知結果の画面"""
    pet = get_object_or_404(Pet, id=pet_id)

    # 権限チェック
    if pet.owner != request.user:
        return redirect("pets:my_page")

    try:
        target_date = date(year, month, day)
    except ValueError:
        raise Http404("日付が正しくありません")

    record = (
        Record.objects.filter(pet=pet, target_date=target_date)
        .select_related("detection_result")
        .first()
    )
    detection_result = getattr(record, "detection_result", None)

    # 記録または検知結果がない日は、カレンダーに戻す
    if detection_result is None:
        messages.error(request, "この日の検知結果はありません")
        return redirect("records:calendar", pet_id=pet_id, year=year, month=month)

    radar_labels, radar_values = build_radar_data(detection_result)
    breakdown = build_breakdown(detection_result)

    context = {
        "pet": pet,
        "target_date": target_date,
        "detection_result": detection_result,
        "radar_labels": radar_labels,
        "radar_values": radar_values,
        "breakdown": breakdown,
    }
    return render(request, "records/result.html", context)


@login_required(login_url="users:login")
def show_latest_result(request, pet_id):
    """最新の検知結果の画面へ移動する"""
    pet = get_object_or_404(Pet, id=pet_id)

    # 権限チェック
    if pet.owner != request.user:
        return redirect("pets:my_page")

    latest = (
        Record.objects.filter(pet=pet, detection_result__isnull=False)
        .order_by("-target_date")
        .first()
    )
    if latest is None:
        messages.error(request, "検知結果がまだありません。先に記録をつけてください")
        return redirect("pets:my_page")

    d = latest.target_date
    return redirect(
        "records:result", pet_id=pet_id, year=d.year, month=d.month, day=d.day
    )
