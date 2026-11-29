from django.urls import path

from . import views

app_name = 'products'

urlpatterns = [
    # API endpointlar
    path('api/categories/', views.CategoryListCreateAPIView.as_view(), name='api_category_list_create'),
    path('api/categories/<int:pk>/', views.CategoryDetailAPIView.as_view(), name='api_category_detail'),
    path('api/products/', views.ProductListCreateAPIView.as_view(), name='api_product_list_create'),
    path('api/products/<int:pk>/', views.ProductDetailAPIView.as_view(), name='api_product_detail'),

    # webdagi viewlar
    # Mahsulot (web)
    path('', views.product_list_view, name='product_list'),
    path('add/', views.product_create_view, name='product_add'),
    path('<int:pk>/edit/', views.product_update_view, name='product_update'),
    path('<int:pk>/delete/', views.product_delete_view, name='product_delete'),

    # Kategoriya (web)
    path('categories/', views.category_list_view, name='category_list'),
    path('categories/add/', views.category_create_view, name='category_add'),
    path('categories/<int:pk>/edit/', views.category_update_view, name='category_update'),
    path('categories/<int:pk>/delete/', views.category_delete_view, name='category_delete'),
]