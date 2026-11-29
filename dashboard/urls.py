from django.urls import path
from sales import views as sales_views
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.landing_page_view, name='landing_page'),
    path('redirect/', views.dashboard_redirect_view, name='dashboard_redirect'),

    # Rollarga mos panellar
    path('owner/dashboard/', views.owner_dashboard_view, name='owner_dashboard'),
    path('manager/', views.manager_dashboard_view, name='manager_dashboard'),
    path('cashier/', views.cashier_dashboard_view, name='cashier_dashboard'),
    path('cashier/pos/', views.cashier_pos_view, name='cashier_pos'),
    path('cashier/pos/save/', views.create_sale_api, name='create_sale_api'),

    # Savdo hisoboti
    path('sales/history/', sales_views.sales_history_filtered_view, name='sales_history'),
    path('sales/report/', sales_views.sales_report_view, name='sales_report'),
    path('sales/export/excel/', sales_views.export_sales_excel, name='export_sales_excel'),

    # Do'konlar
    path('shops/', views.shop_list_view, name='shop_list'),
    path('shops/add/', views.shop_add_view, name='shop_add'),
    path('shops/edit/<int:shop_id>/', views.shop_edit_view, name='shop_edit'),
    # Xodimlar
    path('employees/', views.employees_list_view, name='employees_list'),
    path('employees/<int:user_id>/toggle/', views.toggle_employee_status, name='toggle_employee_status'),
    path('employees/<int:user_id>/remove/', views.remove_employee_from_shop, name='remove_employee_from_shop'),

    # Yordamchi sahifalar
    path('help/', views.help_page_view, name='help_page'),
    path('terms/', views.terms_page, name='terms_page'),
]