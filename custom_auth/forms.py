from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

from .models import Role, ShopProfile, User


class UserLoginForm(AuthenticationForm):
    """Username va parol orqali web login formasi."""

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username kiriting',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parolni kiriting',
        })
    )


class EmployeeCreateForm(forms.ModelForm):
    """Do'kon egasi tomonidan menejer yoki kassir yaratish formasi."""

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Parol kiriting',
        })
    )

    class Meta:
        model = User
        fields = ['username', 'full_name', 'password', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
            'full_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'F.I.O'}),
            'role': forms.Select(
                attrs={'class': 'form-select'},
                choices=[
                    (Role.MANAGER, "Menejer"),
                    (Role.CASHIER, "Kassir"),
                ],
            ),
        }

    def clean_role(self):
        role = self.cleaned_data.get('role')
        if role not in [Role.MANAGER, Role.CASHIER]:
            raise forms.ValidationError("Faqat Menejer yoki Kassir rolini tanlash mumkin.")
        return role

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if password:
            try:
                validate_password(password)
            except DjangoValidationError as exc:
                raise forms.ValidationError(list(exc.messages))
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        raw_password = self.cleaned_data.get('password')
        if raw_password:
            user.set_password(raw_password)
        if commit:
            user.save()
        return user


class ShopProfileForm(forms.ModelForm):
    """Do'kon profili formasi."""

    class Meta:
        model = ShopProfile
        fields = ['name', 'shop_address']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Do'kon nomini kiriting",
            }),
            'shop_address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': "Do'kon manzilini kiriting",
            }),
        }


class UserProfileForm(forms.ModelForm):
    """Foydalanuvchi profilini (F.I.O va avatar) yangilash formasi."""

    class Meta:
        model = User
        fields = ['full_name', 'avatar']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'F.I.O',
            }),
            'avatar': forms.FileInput(attrs={
                'class': 'form-control',
            }),
        }