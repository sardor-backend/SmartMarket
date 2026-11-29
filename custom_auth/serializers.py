from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Role, ShopProfile

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = 'username'

    def validate(self, attrs):
        data = super().validate(attrs)

        if not self.user.is_active:
            raise serializers.ValidationError(
                "Hisobingiz faol emas. Iltimos, ma'muriyat bilan bog'laning."
            )

        shop = ShopProfile.objects.filter(owner=self.user).first()

        data['role'] = str(self.user.role)
        data['username'] = str(self.user.username)
        data['full_name'] = str(self.user.full_name or '')
        data['shop_name'] = str(shop.name) if shop else ''
        return data


class UserSerializer(serializers.ModelSerializer):
    """
    Foydalanuvchi profil ma'lumotlari (read/update).
    """

    role_display = serializers.CharField(source='get_role_display', read_only=True)
    owned_shop_name = serializers.CharField(source='owned_shops.first.name', read_only=True)

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'full_name',
            'role',
            'role_display',
            'avatar',
            'owned_shop_name',
            'is_active',
            'date_joined',
        ]
        read_only_fields = ['id', 'username', 'role', 'role_display', 'owned_shop_name', 'is_active', 'date_joined']


class OwnerRegisterSerializer(serializers.ModelSerializer):
    """
    Yangi do'kon egasi (owner) ni ro'yxatdan o'tkazish.
    Rol har doim server tomonda Role.OWNER qilib belgilanadi.
    """

    password = serializers.CharField(write_only=True, style={'input_type': 'password'})
    password_confirm = serializers.CharField(write_only=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['id', 'username', 'full_name', 'password', 'password_confirm']
        read_only_fields = ['id']

    def validate_username(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Username bo'sh bo'lishi mumkin emas.")
        if User.objects.filter(username__iexact=cleaned).exists():
            raise serializers.ValidationError("Bu username allaqachon band.")
        return cleaned

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': "Parollar bir-biriga mos emas."
            })

        temp_user = User(
            username=attrs.get('username', '').strip(),
            full_name=attrs.get('full_name', '').strip(),
        )
        try:
            validate_password(attrs['password'], user=temp_user)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({'password': list(exc.messages)})

        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        return User.objects.create_user(
            password=password,
            role=Role.OWNER,
            **validated_data,
        )


class ShopProfileSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    employees_count = serializers.IntegerField(source='employees.count', read_only=True)

    class Meta:
        model = ShopProfile
        fields = [
            'id',
            'name',
            'shop_address',
            'owner',
            'owner_username',
            'employees_count',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'owner', 'owner_username', 'employees_count', 'created_at', 'updated_at']

    def validate_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Do'kon nomi bo'sh bo'lishi mumkin emas.")
        return cleaned