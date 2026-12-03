from django import forms

from custom_auth.models import ShopProfile
from .models import Category, Product


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'parent']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Kategoriya nomini kiriting...",
            }),
            'parent': forms.Select(attrs={
                'class': 'form-select',
            }),
        }
        labels = {
            'name': "Kategoriya nomi",
            'parent': "Ota kategoriya",
        }

    def __init__(self, *args, **kwargs):
        shop = kwargs.pop('shop', None)
        super().__init__(*args, **kwargs)
        self.shop = shop or getattr(self.instance, 'shop', None)
        self.fields['parent'].required = False

        if self.shop is not None:
            parent_qs = Category.objects.filter(shop=self.shop, is_active=True).order_by('name')
            if self.instance and self.instance.pk:
                parent_qs = parent_qs.exclude(pk=self.instance.pk)
            self.fields['parent'].queryset = parent_qs
        else:
            self.fields['parent'].queryset = Category.objects.none()

    def clean_name(self):
        name = (self.cleaned_data.get('name') or '').strip()
        if not name:
            raise forms.ValidationError("Kategoriya nomi bo'sh bo'lishi mumkin emas.")

        if self.shop is not None:
            qs = Category.objects.filter(shop=self.shop, name__iexact=name)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("Bu do'konda bunday nomli kategoriya allaqachon mavjud.")

        return name

    def clean_parent(self):
        parent = self.cleaned_data.get('parent')
        if parent is None:
            return None

        if self.shop is not None and parent.shop_id != self.shop.id:
            raise forms.ValidationError("Ota kategoriya boshqa do'konga tegishli.")

        if self.instance and self.instance.pk:
            if parent.pk == self.instance.pk:
                raise forms.ValidationError("Kategoriya o'ziga ota kategoriya bo'la olmaydi.")

            visited = {self.instance.pk}
            current = parent
            while current is not None:
                if current.pk in visited:
                    raise forms.ValidationError("Kategoriyalar o'rtasida aylanma bog'lanish mumkin emas.")
                visited.add(current.pk)
                current = current.parent

        return parent


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'title',
            'category',
            'price',
            'cost_price',
            'stock',
            'unit',
            'min_stock',
            'description',
            'image',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Mahsulot nomi...",
            }),
            'category': forms.Select(attrs={
                'class': 'form-select',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': "Sotuv narxi (so'm)",
                'step': '0.01',
                'min': '0',
            }),
            'cost_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': "Tan narxi (so'm)",
                'step': '0.01',
                'min': '0',
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': "Ombordagi miqdori",
                'step': '0.001',
                'min': '0',
            }),
            'unit': forms.Select(attrs={
                'class': 'form-select',
            }),
            'min_stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': "Minimal qoldiq",
                'step': '0.001',
                'min': '0',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': "Mahsulot haqida qo'shimcha ma'lumot",
                'rows': 3,
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
        }
        labels = {
            'title': "Mahsulot nomi",
            'category': "Kategoriya",
            'price': "Sotuv narxi",
            'cost_price': "Tan narxi",
            'stock': "Ombordagi miqdori",
            'unit': "O'lchov birligi",
            'min_stock': "Minimal qoldiq",
            'description': "Tavsifi",
            'image': "Rasmi",
        }

    def __init__(self, *args, **kwargs):
        self.shop: ShopProfile | None = kwargs.pop('shop', None)
        super().__init__(*args, **kwargs)
        self.fields['category'].required = False

        if self.shop is not None:
            self.fields['category'].queryset = Category.objects.filter(
                shop=self.shop,
                is_active=True,
            ).order_by('name')
        else:
            self.fields['category'].queryset = Category.objects.none()

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        if not title:
            raise forms.ValidationError("Mahsulot nomi bo'sh bo'lishi mumkin emas.")
        return title

    def clean_category(self):
        category = self.cleaned_data.get('category')
        if category is not None and self.shop is not None and category.shop_id != self.shop.id:
            raise forms.ValidationError("Tanlangan kategoriya boshqa do'konga tegishli.")
        return category

    def _clean_non_negative(self, field_name, label):
        value = self.cleaned_data.get(field_name)
        if value is not None and value < 0:
            raise forms.ValidationError(f"{label} manfiy bo'lishi mumkin emas.")
        return value

    def clean_price(self):
        return self._clean_non_negative('price', "Sotuv narxi")

    def clean_cost_price(self):
        return self._clean_non_negative('cost_price', "Tan narxi")

    def clean_stock(self):
        return self._clean_non_negative('stock', "Ombordagi miqdor")

    def clean_min_stock(self):
        return self._clean_non_negative('min_stock', "Minimal qoldiq")