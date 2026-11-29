from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from custom_auth.forms import EmployeeCreateForm, ShopProfileForm, UserLoginForm, UserProfileForm
from custom_auth.models import Role, ShopProfile

User = get_user_model()


def owner_only(user):
    return bool(user and user.is_authenticated and user.is_active and user.role == Role.OWNER)


def user_login_view(request):
    if request.user.is_authenticated:
        return redirect('custom_auth:profile_settings')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not user.is_active:
                messages.error(request, "Hisobingiz faol emas.")
                return render(request, 'custom_auth/login.html', {'form': form})

            login(request, user)
            messages.success(request, "Tizimga muvaffaqiyatli kirdingiz.")
            return redirect('custom_auth:profile_settings')
        messages.error(request, "Username yoki parol noto'g'ri.")
    else:
        form = UserLoginForm()

    return render(request, 'custom_auth/login.html', {'form': form})


@login_required
def logout_page(request):
    logout(request)
    messages.info(request, "Tizimdan chiqdingiz.")
    return redirect('custom_auth:login')


@login_required
def profile_settings(request):
    user = request.user
    shop = ShopProfile.objects.filter(owner=user).first() if user.role == Role.OWNER else None

    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, request.FILES, instance=user)
        shop_form = ShopProfileForm(request.POST, instance=shop) if user.role == Role.OWNER else None

        user_valid = user_form.is_valid()
        shop_valid = shop_form.is_valid() if shop_form is not None else True

        if user_valid and shop_valid:
            with transaction.atomic():
                user_form.save()
                if shop_form is not None:
                    shop_obj = shop_form.save(commit=False)
                    shop_obj.owner = user
                    shop_obj.save()
            messages.success(request, "Ma'lumotlar saqlandi.")
            return redirect('custom_auth:profile_settings')

        messages.error(request, "Ma'lumotlarni tekshiring, xatolik bor.")
    else:
        user_form = UserProfileForm(instance=user)
        shop_form = ShopProfileForm(instance=shop) if user.role == Role.OWNER else None

    return render(
        request,
        'custom_auth/owner_settings.html',
        {'user_form': user_form, 'shop_form': shop_form, 'shop': shop},
    )


@login_required
@user_passes_test(owner_only)
def register_employee(request):
    shop_profile = ShopProfile.objects.filter(owner=request.user).first()
    if not shop_profile:
        messages.warning(request, "Avval do'kon profilini yarating.")
        return redirect('custom_auth:profile_settings')

    if request.method == 'POST':
        form = EmployeeCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                employee = form.save()
                shop_profile.employees.add(employee)
            messages.success(request, f"{employee.username} do'konga xodim sifatida qo'shildi.")
            return redirect('custom_auth:employee_list')
        messages.error(request, "Formada xatolik bor.")
    else:
        form = EmployeeCreateForm()

    return render(
        request,
        'custom_auth/register_employee.html',
        {'form': form, 'shop_profile': shop_profile},
    )


@login_required
@user_passes_test(owner_only)
def employee_list_view(request):
    shop_ids = ShopProfile.objects.filter(owner=request.user).values_list('id', flat=True)
    employees = (
        User.objects.filter(working_shops__id__in=shop_ids)
        .prefetch_related('working_shops')
        .distinct()
        .order_by('-date_joined')
    )
    return render(request, 'custom_auth/employee_list.html', {'employees': employees})


@login_required
@user_passes_test(owner_only)
def employee_toggle_status_view(request, employee_id):
    # bu funksiya frontend da tugma ko'rinishida boshqariladi
    if request.method != 'POST':
        return redirect('custom_auth:employee_list')

    shop_ids = ShopProfile.objects.filter(owner=request.user).values_list('id', flat=True)
    employee = get_object_or_404(User, id=employee_id, working_shops__id__in=shop_ids)

    employee.is_active = not employee.is_active
    employee.save(update_fields=['is_active', 'updated_at'])

    holat = "faollashtirildi" if employee.is_active else "bloklandi"
    messages.success(request, f"Xodim {holat}.")
    return redirect('custom_auth:employee_list')


@login_required
@user_passes_test(owner_only)
def shop_delete_view(request, shop_id):
    if request.method != 'POST':
        return redirect('custom_auth:profile_settings')

    shop = get_object_or_404(ShopProfile, id=shop_id, owner=request.user)
    shop.delete()
    messages.success(request, "Do'kon o'chirildi.")
    return redirect('custom_auth:profile_settings')