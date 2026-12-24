from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from pets.models import Pet
from .models import Record
from .forms import RecordFormStep1, RecordFormStep2, RecordFormStep3
from .services import run_detection_safely
from django.contrib import messages
import calendar
from datetime import datetime
from datetime import date, datetime
from django.http import Http404
from .presenters import build_breakdown, build_radar_data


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

    # ステップ管理（1〜3の範囲に制限）
    step = request.session.get("record_step", 1)
    if step not in STEP_FORMS:
        step = 1

    form_class = STEP_FORMS[step]
    target_date = timezone.localdate()  # デフォルトは今日の日付

    if request.method == "POST":
        form = form_class(request.POST)

        if form.is_valid():
            # これまでのステップのデータとマージしてセッションに保存
            record_data = request.session.get("record_data", {})
            record_data.update(form.cleaned_data)
            if step == 1:
                record_data['target_date']= record_data['target_date'].isoformat()
            request.session["record_data"] = record_data

            if step < 3:
                # 次のステップへ
                request.session["record_step"] = step + 1
                return redirect("records:create", pet_id=pet_id)
            
            else:
                # 最終ステップ：全データをまとめて保存
                target_date = datetime.strptime(record_data.pop('target_date'), "%Y-%m-%d").date()
                record, _ = Record.objects.update_or_create(
                    pet=pet,
                    target_date=target_date,
                    defaults=record_data,
                )

                # 検知処理（失敗しても記録の保存は成功させる）
                run_detection_safely(record)

                # セッションをクリア
                request.session.pop("record_step", None)
                request.session.pop("record_data", None)

                messages.success(request, "記録を保存しました")
                return redirect(
                    "records:result",
                    pet_id=pet_id,
                    year=target_date.year,
                    month=target_date.month,
                    day=target_date.day,
                )
    else:
        date_param = request.GET.get('date')
        
        
        if date_param and step == 1:
            target_date = datetime.strptime(date_param, "%Y-%m-%d").date()

            today = timezone.localdate()

            if target_date > today:
                messages.error(request, "未来の日付は選択できません")
                return redirect("records:calendar", pet_id=pet_id, year=today.year, month=today.month)

            form = form_class(initial={'target_date': target_date})
            
        else:
            if step == 1:
                form = form_class(initial={'target_date': target_date})
            else:
                form = form_class()

            record_data = request.session.get("record_data", {})
            saved_data = record_data.get('target_date')
            if saved_data:
                target_date = datetime.strptime(saved_data, "%Y-%m-%d").date()


    context = {
        "form": form,
        "pet": pet,
        "step": step,
        "total_steps": 3,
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

    # カレンダーの作成   
    records = Record.objects.filter(
        pet=pet, target_date__year=year, target_date__month=month
        ).select_related("detection_result")

    list_days_record = [] #記録がある日
    list_days_result = [] #検知結果がある日
    list_days_changed = [] #変化が検知された日

    for record in records:
        day = record.target_date.day
        list_days_record.append(day)
        detection_result = getattr(record, "detection_result", None)
        if detection_result is not None:
            list_days_result.append(day)
            if detection_result.is_changed:
                list_days_changed.append(day)

    calendar.setfirstweekday(calendar.SUNDAY)
    
    cal = calendar.monthcalendar(year, month)

    if month == 1:
        prev_year = year - 1
        prev_month = 12
    else:
        prev_year = year
        prev_month = month - 1

    if month == 12:
        next_year = year + 1
        next_month = 1
    else:
        next_year = year
        next_month = month + 1

    today = timezone.localdate()
    if (year, month) > (today.year, today.month):
        future_days = list(range(1, calendar.monthrange(year, month)[1] + 1))
    elif(year, month) == (today.year, today.month):
        future_days = list(range(today.day + 1, calendar.monthrange(year, month)[1] + 1))
    else:
        future_days = []               



    context = {
        "cal": cal,
        "list_days_record": list_days_record,
        "pet":pet,
        "year":year,
        "month":month,
        "prev_year": prev_year,
        "prev_month": prev_month,
        "next_year": next_year,
        "next_month": next_month,
        "future_days": future_days,
        "list_days_record": list_days_record,
        "list_days_result": list_days_result,
        "list_days_changed": list_days_changed,
    }

    return render(request,"records/calendar.html", context)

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

