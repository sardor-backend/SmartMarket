from django.db import transaction
from rest_framework import generics, status
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from custom_auth.models import Role, ShopProfile
from custom_auth.permissions import IsOwner, RequireReLoginEvery4Days
from ..models import Category, Product
from ..serializers import CategorySerializer, ProductSerializer


def get_shop_for_user(user):
    if not user or not user.is_authenticated:
        return None
    if user.role == Role.OWNER:
        return ShopProfile.objects.filter(owner=user).order_by('id').first()
    return ShopProfile.objects.filter(employees=user).order_by('id').first()


class CategoryListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsOwner(), RequireReLoginEvery4Days()]
        return [IsAuthenticated(), RequireReLoginEvery4Days()]

    def get_queryset(self):
        shop = get_shop_for_user(self.request.user)
        if not shop:
            return Category.objects.none()
        return (
            Category.objects.select_related('shop', 'owner', 'parent')
            .filter(shop=shop)
            .order_by('name')
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['shop'] = get_shop_for_user(self.request.user)
        return context

    def perform_create(self, serializer):
        shop = get_shop_for_user(self.request.user)
        # agar userning bogliq dokoni bolmasa yaratishi so'raladi
        if not shop:
            raise ValidationError("Avval do'kon profili yaratilishi kerak.")
        with transaction.atomic():
            serializer.save(shop=shop, owner=self.request.user)


class CategoryDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsOwner(), RequireReLoginEvery4Days()]
        return [IsAuthenticated(), RequireReLoginEvery4Days()]

    def get_queryset(self):
        shop = get_shop_for_user(self.request.user)
        if not shop:
            return Category.objects.none()
        return Category.objects.select_related('shop', 'owner', 'parent').filter(shop=shop)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['shop'] = get_shop_for_user(self.request.user)
        return context


class ProductListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsOwner(), RequireReLoginEvery4Days()]
        return [IsAuthenticated(), RequireReLoginEvery4Days()]

    def get_queryset(self):
        shop = get_shop_for_user(self.request.user)
        if not shop:
            return Product.objects.none()
        # bu yerda mahsulotlardan dokona tegishlilarini owneri, categoriyasi, yaratilgan vaqti buyicha saralab olib beradi
        qs = (
            Product.objects.select_related('shop', 'owner', 'category')
            .filter(shop=shop)
            .order_by('-created_at')
        )
        category_id = self.request.query_params.get('category')
        if category_id:
            qs = qs.filter(category_id=category_id)
        return qs

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['shop'] = get_shop_for_user(self.request.user)
        return context

    def perform_create(self, serializer):
        shop = get_shop_for_user(self.request.user)
        if not shop:
            raise ValidationError("Avval do'kon profili yaratilishi kerak.")
        with transaction.atomic():
            serializer.save(shop=shop, owner=self.request.user)


class ProductDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductSerializer

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsOwner(), RequireReLoginEvery4Days()]
        return [IsAuthenticated(), RequireReLoginEvery4Days()]

    def get_queryset(self):
        shop = get_shop_for_user(self.request.user)
        if not shop:
            return Product.objects.none()
        return Product.objects.select_related('shop', 'owner', 'category').filter(shop=shop)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['shop'] = get_shop_for_user(self.request.user)
        return context