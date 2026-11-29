from django.contrib import admin, messages
from django.db import transaction
from django.db.models import F
from django.urls import reverse
from django.utils.html import format_html

from products.models import Product
from .models import Sale, SaleItem


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    readonly_fields = ('product_link', 'quantity', 'price', 'cost_price')
    fields = ('product_link', 'quantity', 'price', 'cost_price')
    can_delete = False

    @admin.display(description="Mahsulot")
    def product_link(self, obj):
        if not obj.pk or not obj.product_id:
            return "—"
        url = reverse('admin:products_product_change', args=[obj.product_id])
        return format_html('<a href="{}">{}</a>', url, obj.product.title)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'shop_link',
        'cashier_link',
        'total_amount',
        'profit',
        'items_link',
        'is_returned',
        'created_at',
    )
    list_filter = ('is_returned', 'shop', 'cashier', 'created_at')
    search_fields = ('id', 'shop__name', 'cashier__username', 'cashier__full_name')
    readonly_fields = ('created_at',)
    inlines = [SaleItemInline]
    ordering = ('-created_at',)
    actions = ['mark_as_returned_and_restock']

    @admin.display(description="Do'kon")
    def shop_link(self, obj):
        url = reverse('admin:custom_auth_shopprofile_change', args=[obj.shop_id])
        return format_html('<a href="{}">{}</a>', url, obj.shop.name)

    @admin.display(description="Kassir")
    def cashier_link(self, obj):
        if not obj.cashier_id:
            return "—"
        url = reverse('admin:custom_auth_user_change', args=[obj.cashier_id])
        return format_html('<a href="{}">{}</a>', url, obj.cashier.username)

    @admin.display(description="Chek tarkibi")
    def items_link(self, obj):
        url = f"{reverse('admin:sales_saleitem_changelist')}?sale__id__exact={obj.pk}"
        return format_html('<a href="{}">{} ta mahsulot</a>', url, obj.items.count())

    @admin.action(description="Tanlangan cheklarni qaytarilgan deb belgilash va omborni tiklash")
    def mark_as_returned_and_restock(self, request, queryset):
        returned_count = 0
        skipped_count = 0

        for sale_obj in queryset:
            with transaction.atomic():
                sale = Sale.objects.select_for_update().filter(pk=sale_obj.pk).first()
                if not sale or sale.is_returned:
                    skipped_count += 1
                    continue

                items = list(sale.items.select_related('product'))
                for item in items:
                    Product.objects.filter(pk=item.product_id).update(
                        stock=F('stock') + item.quantity
                    )

                sale.is_returned = True
                sale.save(update_fields=['is_returned'])
                returned_count += 1

        if returned_count:
            self.message_user(
                request,
                f"{returned_count} ta chek qaytarilgan deb belgilandi va ombor qoldiqlari tiklandi.",
                level=messages.SUCCESS,
            )
        if skipped_count:
            self.message_user(
                request,
                f"{skipped_count} ta chek allaqachon qaytarilgani uchun o'tkazib yuborildi.",
                level=messages.WARNING,
            )


@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'sale_link', 'product_link', 'shop_link', 'quantity', 'price', 'cost_price')
    list_filter = ('sale__shop', 'product__category', 'sale__is_returned')
    search_fields = ('product__title', 'sale__id', 'sale__shop__name')

    @admin.display(description="Chek")
    def sale_link(self, obj):
        url = reverse('admin:sales_sale_change', args=[obj.sale_id])
        return format_html('<a href="{}">Chek #{}</a>', url, obj.sale_id)

    @admin.display(description="Mahsulot")
    def product_link(self, obj):
        url = reverse('admin:products_product_change', args=[obj.product_id])
        return format_html('<a href="{}">{}</a>', url, obj.product.title)

    @admin.display(description="Do'kon")
    def shop_link(self, obj):
        url = reverse('admin:custom_auth_shopprofile_change', args=[obj.sale.shop_id])
        return format_html('<a href="{}">{}</a>', url, obj.sale.shop.name)