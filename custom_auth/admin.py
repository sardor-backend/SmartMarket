from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.urls import reverse
from django.utils.html import format_html

from .models import ShopProfile, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = (
        'id',
        'username',
        'full_name',
        'role',
        'avatar',
        'owned_shops_link',
        'working_shops_link',
        'is_active',
        'is_staff',
        'date_joined',
    )
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser')
    search_fields = ('username', 'full_name')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined', 'updated_at', 'last_login')
    list_display_links = ['username']


    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ("Shaxsiy ma'lumotlar", {'fields': ('full_name', 'role', 'avatar')}),
        ("Huquqlar", {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ("Sanalar", {'fields': ('last_login', 'date_joined', 'updated_at')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'full_name', 'role', 'password1', 'password2', 'is_active', 'is_staff'),
        }),
    )

    @admin.display(description="Do'konlari (Owner)")
    def owned_shops_link(self, obj):
        count = obj.owned_shops.count()
        if not count:
            return "—"
        url = f"{reverse('admin:custom_auth_shopprofile_changelist')}?owner__id__exact={obj.pk}"
        return format_html('<a href="{}">{} ta do\'kon</a>', url, count)

    @admin.display(description="Ishlaydigan do'konlari")
    def working_shops_link(self, obj):
        count = obj.working_shops.count()
        if not count:
            return "—"
        url = f"{reverse('admin:custom_auth_shopprofile_changelist')}?employees__id__exact={obj.pk}"
        return format_html('<a href="{}">{} ta do\'kon</a>', url, count)


@admin.register(ShopProfile)
class ShopProfileAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'owner_link',
        'shop_address',
        'catalog_links',
        'sales_link',
        'is_active',
        'created_at',
    )
    list_filter = ('is_active', 'created_at', 'owner')
    search_fields = ('name', 'shop_address', 'owner__username', 'owner__full_name')
    list_display_links = ['name']
    filter_horizontal = ('employees',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)

    @admin.display(description="Egasi")
    def owner_link(self, obj):
        if not obj.owner_id:
            return "—"
        url = reverse('admin:custom_auth_user_change', args=[obj.owner_id])
        return format_html('<a href="{}">{}</a>', url, obj.owner.username)

    @admin.display(description="Katalog")
    def catalog_links(self, obj):
        cat_url = f"{reverse('admin:products_category_changelist')}?shop__id__exact={obj.pk}"
        prod_url = f"{reverse('admin:products_product_changelist')}?shop__id__exact={obj.pk}"
        return format_html(
            '<a href="{}">Kategoriyalar ({})</a> | <a href="{}">Mahsulotlar ({})</a>',
            cat_url,
            obj.categories.count(),
            prod_url,
            obj.products.count(),
        )

    @admin.display(description="Savdolar")
    def sales_link(self, obj):
        url = f"{reverse('admin:sales_sale_changelist')}?shop__id__exact={obj.pk}"
        return format_html('<a href="{}">Cheklar ({})</a>', url, obj.sales.count())