from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib.auth import logout
from pets.forms import PetForm
from pets.models import Pet
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

@login_required(login_url='users:login')
def create_pet(request):
    """ペット登録ビュー"""
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            pet.owner = request.user
            pet.save()
            return redirect('pets:my_page')
    else:
        form = PetForm()
    return render(request, 'pets/register.html', {'form': form})

@login_required(login_url='users:login')
def my_page(request):
    """マイページ"""
    pets = Pet.objects.filter(owner=request.user)
    return render(request, 'pets/my_page.html', {'pets': pets})

def edit_pet(request, pet_id):
    """ペット編集ビュー"""
    pet = get_object_or_404(Pet, id=pet_id)

    # 持ち主以外は編集できない
    if pet.owner != request.user:
        return redirect('pets:my_page')

    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES, instance=pet)
        if form.is_valid():
            form.save()
            messages.success(request, "ペット情報を修正しました。")
            return redirect('pets:my_page')
    else:
        form = PetForm(instance=pet)
    return render(request, 'pets/edit.html', {'form': form, 'pet': pet})

@login_required(login_url="users:login")
def show_settings(request):
    """設定画面"""
    pet = Pet.objects.filter(owner=request.user).order_by("id").first()
    today = timezone.localdate()
    context = {"pet": pet, "year": today.year, "month": today.month}
    return render(request, "pets/settings.html", context)


@login_required(login_url="users:login")
def show_account(request):
    """アカウント画面"""
    return render(request, "pets/account.html")
