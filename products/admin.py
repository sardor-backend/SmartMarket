from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'slug',
        'shop_link',
        'parent_link',
        'products_link',
        'owner_link',
        'is_active',
        'created_at',
    )
    list_display_links = ['name', ]
    list_filter = ('is_active', 'shop', 'created_at')
    search_fields = ('name', 'slug', 'shop__name', 'owner__username')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at',)
    ordering = ('shop', 'name')

    @admin.display(description="Do'kon")
    def shop_link(self, obj):
        url = reverse('admin:custom_auth_shopprofile_change', args=[obj.shop_id])
        return format_html('<a href="{}">{}</a>', url, obj.shop.name)

    @admin.display(description="Ota kategoriya")
    def parent_link(self, obj):
        if not obj.parent_id:
            return "—"
        url = reverse('admin:products_category_change', args=[obj.parent_id])
        return format_html('<a href="{}">{}</a>', url, obj.parent.name)

    @admin.display(description="Mahsulotlar")
    def products_link(self, obj):
        url = f"{reverse('admin:products_product_changelist')}?category__id__exact={obj.pk}"
        return format_html('<a href="{}">{} ta mahsulot</a>', url, obj.products.count())

    @admin.display(description="Egasi")
    def owner_link(self, obj):
        url = reverse('admin:custom_auth_user_change', args=[obj.owner_id])
        return format_html('<a href="{}">{}</a>', url, obj.owner.username)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'image',
        'shop_link',
        'category_link',
        'price',
        'cost_price',
        'stock',
        'unit',
        'min_stock',
        'sales_link',
        'is_active',
        'created_at',
    )
    list_filter = ('is_active', 'unit', 'shop', 'category', 'created_at')
    search_fields = ('title', 'description', 'shop__name', 'category__name')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    @admin.display(description="Do'kon")
    def shop_link(self, obj):
        url = reverse('admin:custom_auth_shopprofile_change', args=[obj.shop_id])
        return format_html('<a href="{}">{}</a>', url, obj.shop.name)

    @admin.display(description="Kategoriya")
    def category_link(self, obj):
        if not obj.category_id:
            return "—"
        url = reverse('admin:products_category_change', args=[obj.category_id])
        return format_html('<a href="{}">{}</a>', url, obj.category.name)

    @admin.display(description="Sotuv qatorlari")
    def sales_link(self, obj):
        url = f"{reverse('admin:sales_saleitem_changelist')}?product__id__exact={obj.pk}"
        return format_html('<a href="{}">{} ta yozuv</a>', url, obj.sale_items.count())