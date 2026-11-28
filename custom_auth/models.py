from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class Role(models.TextChoices):
    OWNER = 'owner', "Do'kon egasi"
    MANAGER = 'manager', "Menejer"
    CASHIER = 'cashier', "Kassir"


class UserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError("Username kiritilishi shart!")

        username = username.strip()
        extra_fields.setdefault('role', Role.OWNER)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)

        user = self.model(username=username, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', Role.OWNER)

        if extra_fields.get('is_staff') is not True:
            raise ValueError("Superuser uchun is_staff=True bo'lishi shart!")
        if extra_fields.get('is_superuser') is not True:
            raise ValueError("Superuser uchun is_superuser=True bo'lishi shart!")
        if not password:
            raise ValueError("Superuser uchun parol kiritilishi shart!")

        return self.create_user(username, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    SmartMarket foydalanuvchilari (Owner, Manager, Cashier).
    Kirish uchun asosiy identifikator: username.
    """

    username = models.CharField(max_length=150, unique=True)
    full_name = models.CharField(max_length=255, blank=True, default='')
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.OWNER,
    )
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        ordering = ['-date_joined']

    def __str__(self):
        return self.username


class ShopProfile(models.Model):
    """
    Do'kon ma'lumotlari va unga biriktirilgan xodimlar.
    """

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='owned_shops',
        verbose_name="Do'kon egasi",
    )
    name = models.CharField(max_length=100, verbose_name="Do'kon nomi")
    shop_address = models.CharField(max_length=255, blank=True, default='', verbose_name="Manzil")
    employees = models.ManyToManyField(
        User,
        related_name='working_shops',
        blank=True,
        verbose_name="Xodimlar",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Do'kon profili"
        verbose_name_plural = "Do'kon profillari"
        ordering = ['-created_at']

    def __str__(self):
        return self.name