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
        'connected_shops_display',
        'avatar_preview',
        'owned_shops_link',
        'working_shops_link',
        'is_active',
        'is_staff',
        'date_joined',
    )
    list_display_links = ('id', 'username')
    list_filter = ('role', 'is_active', 'is_staff', 'is_superuser')
    search_fields = ('username', 'full_name', 'owned_shops__name', 'working_shops__name')
    ordering = ('-date_joined',)
    readonly_fields = ('date_joined', 'updated_at', 'last_login')
    actions = ('activate_users',)

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ("Shaxsiy ma'lumotlar", {'fields': ('full_name', 'role', 'avatar')}),
        (
            "Huquqlar",
            {
                'fields': (
                    'is_active',
                    'is_staff',
                    'is_superuser',
                    'groups',
                    'user_permissions',
                )
            },
        ),
        ("Sanalar", {'fields': ('last_login', 'date_joined', 'updated_at')}),
    )

    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': (
                    'username',
                    'full_name',
                    'role',
                    'password1',
                    'password2',
                    'is_active',
                    'is_staff',
                ),
            },
        ),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.prefetch_related('owned_shops', 'working_shops')

    @admin.display(description="Bog'langan do'konlar")
    def connected_shops_display(self, obj):
        items = []

        for shop in obj.owned_shops.all():
            items.append(f"{shop.name} (Owner)")

        for shop in obj.working_shops.all():
            label = f"{shop.name} (Xodim)"
            if label not in items:
                items.append(label)

        if not items:
            return format_html('<span style="color: #9ca3af;">Biriktirilmagan</span>')

        return format_html("<br>".join(items))

    @admin.display(description="Avatar")
    def avatar_preview(self, obj):
        if not obj.avatar:
            return "—"
        return format_html(
            '<a href="{0}" target="_blank" rel="noopener">'
            '<img src="{0}" alt="{1}" width="32" height="32" '
            'style="object-fit: cover; border-radius: 50%;" /></a>',
            obj.avatar.url,
            obj.username,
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

    @admin.action(description="Tanlangan foydalanuvchilarni faollashtirish (is_active=True)")
    def activate_users(self, request, queryset):
        updated = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, f"{updated} ta foydalanuvchi faollashtirildi.")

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
    list_display_links = ('id', 'name')
    list_filter = ('is_active', 'created_at', 'owner')
    search_fields = ('name', 'shop_address', 'owner__username', 'owner__full_name')
    filter_horizontal = ('employees',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('owner')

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