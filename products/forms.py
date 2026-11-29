from django import forms

from custom_auth.models import ShopProfile
from .models import Category, Product


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'parent']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control bg-dark text-white border-secondary',
                'placeholder': "Kategoriya nomini kiriting...",
            }),
            'parent': forms.Select(attrs={
                'class': 'form-select bg-dark text-white border-secondary',
            }),
        }
        labels = {
            'name': "Kategoriya nomi",
            'parent': "Ota kategoriya",
        }

    def __init__(self, *args, **kwargs):
        self.shop: ShopProfile | None = kwargs.pop('shop', None)
        super().__init__(*args, **kwargs)
        self.fields['parent'].required = False

        if self.shop is not None:
            parent_qs = Category.objects.filter(shop=self.shop, is_active=True)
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
                'class': 'form-control bg-dark text-white border-secondary',
                'placeholder': "Mahsulot nomi...",
            }),
            'category': forms.Select(attrs={
                'class': 'form-select bg-dark text-white border-secondary',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control bg-dark text-white border-secondary',
                'placeholder': "Sotuv narxi (so'm)",
                'step': '0.01',
                'min': '0',
            }),
            'cost_price': forms.NumberInput(attrs={
                'class': 'form-control bg-dark text-white border-secondary',
                'placeholder': "Tan narxi (so'm)",
                'step': '0.01',
                'min': '0',
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control bg-dark text-white border-secondary',
                'placeholder': "Ombordagi miqdori",
                'step': '0.001',
                'min': '0',
            }),
            'unit': forms.Select(attrs={
                'class': 'form-select bg-dark text-white border-secondary',
            }),
            'min_stock': forms.NumberInput(attrs={
                'class': 'form-control bg-dark text-white border-secondary',
                'placeholder': "Minimal qoldiq",
                'step': '0.001',
                'min': '0',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control bg-dark text-white border-secondary',
                'placeholder': "Mahsulot haqida qo'shimcha ma'lumot",
                'rows': 3,
            }),
            'image': forms.FileInput(attrs={
                'class': 'form-control bg-dark text-white border-secondary',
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
        shop: ShopProfile | None = kwargs.pop('shop', None)
        super().__init__(*args, **kwargs)
        self.fields['category'].required = False

        if shop is not None:
            self.fields['category'].queryset = Category.objects.filter(shop=shop, is_active=True)
        else:
            self.fields['category'].queryset = Category.objects.none()

    def clean_title(self):
        title = (self.cleaned_data.get('title') or '').strip()
        if not title:
            raise forms.ValidationError("Mahsulot nomi bo'sh bo'lishi mumkin emas.")
        return title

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