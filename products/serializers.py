from decimal import Decimal
from rest_framework import serializers

from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField(source='shop.name', read_only=True)
    parent_name = serializers.CharField(source='parent.name', read_only=True)

    class Meta:
        model = Category
        fields = [
            'id',
            'shop',
            'shop_name',
            'owner',
            'name',
            'slug',
            'parent',
            'parent_name',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'shop', 'shop_name', 'owner', 'parent_name', 'created_at']

    def validate_name(self, value):
        cleaned = (value or '').strip()
        if not cleaned:
            raise serializers.ValidationError("Kategoriya nomi bo'sh bo'lishi mumkin emas.")
        return cleaned

    def validate(self, attrs):
        shop = self.context.get('shop') or (self.instance.shop if self.instance else None)
        name = attrs.get('name', self.instance.name if self.instance else '')
        parent = attrs.get('parent', self.instance.parent if self.instance else None)

        if shop is not None and name:
            qs = Category.objects.filter(shop=shop, name__iexact=name.strip())
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"name": "Bu do'konda bunday nomli kategoriya allaqachon mavjud."}
                )

        if parent is not None:
            if self.instance and parent.pk == self.instance.pk:
                raise serializers.ValidationError(
                    {"parent": "Kategoriya o'ziga ota kategoriya bo'la olmaydi."}
                )
            if shop is not None and parent.shop_id != shop.id:
                raise serializers.ValidationError(
                    {"parent": "Ota kategoriya boshqa do'konga tegishli."}
                )

            # Aylanma bog'lanish (cycle) tekshiruvi
            if self.instance:
                visited = {self.instance.pk}
                current = parent
                while current is not None:
                    if current.pk in visited:
                        raise serializers.ValidationError(
                            {"parent": "Kategoriyalar o'rtasida aylanma bog'lanish bo'lishi mumkin emas."}
                        )
                    visited.add(current.pk)
                    current = current.parent

        return attrs


class ProductSerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField(source='shop.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    unit_display = serializers.CharField(source='get_unit_display', read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'shop',
            'shop_name',
            'owner',
            'category',
            'category_name',
            'title',
            'description',
            'price',
            'cost_price',
            'stock',
            'unit',
            'unit_display',
            'min_stock',
            'image',
            'is_active',
            'created_at',
        ]
        read_only_fields = [
            'id',
            'shop',
            'shop_name',
            'owner',
            'category_name',
            'unit_display',
            'created_at',
        ]

    def validate_title(self, value):
        cleaned = (value or '').strip()
        if not cleaned:
            raise serializers.ValidationError("Mahsulot nomi bo'sh bo'lishi mumkin emas.")
        return cleaned

    def validate(self, attrs):
        shop = self.context.get('shop') or (self.instance.shop if self.instance else None)
        category = attrs.get('category', self.instance.category if self.instance else None)

        if category is not None and shop is not None and category.shop_id != shop.id:
            raise serializers.ValidationError(
                {"category": "Tanlangan kategoriya boshqa do'konga tegishli."}
            )

        non_negative_fields = {
            'price': "Sotuv narxi",
            'cost_price': "Tan narxi",
            'stock': "Ombordagi miqdor",
            'min_stock': "Minimal qoldiq",
        }
        errors = {}
        for field_name, label in non_negative_fields.items():
            val = attrs.get(field_name, getattr(self.instance, field_name, None) if self.instance else None)
            if val is not None and val < Decimal('0'):
                errors[field_name] = f"{label} manfiy bo'lishi mumkin emas."

        if errors:
            raise serializers.ValidationError(errors)

        return attrs