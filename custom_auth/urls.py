from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

app_name = 'custom_auth'

urlpatterns = [
    path('login/', views.user_login_view, name='login'), # tizimga kiritadi
    path('register/', views.register_view, name='register'), # royxatdan otkazadi
    path('logout/', views.logout_page, name='logout'),   # userning sessiyasini yopib  chiqarib yuboradi
    path('profile/', views.profile_settings, name='profile_settings'),  # profile sozlamalari
    path('employees/', views.employee_list_view, name='employee_list'), #  do'kon egalariga do'koniga tegishli xodimlar royxati
    path('employees/<int:user_id>/edit/', views.employee_edit_view, name='employee_edit'),  # xodimni malumtlarini ozgartirish
    path('employees/add/', views.register_employee, name='register_employee'),  # dokon egasi uchun xodim qoshish
    path('employees/<int:employee_id>/toggle/', views.employee_toggle_status_view, name='employee_toggle_status'), # owner uz xodimining is_active ustuni uzgartirish uchun
    path('shops/<int:shop_id>/delete/', views.shop_delete_view, name='shop_delete'),   # owner uziga tegishli do'kon profilini ochirishi
    path('password-change/', views.password_change_view, name='password_change'),
    # api lar royxati
    path('api/register/', views.RegisterAPIView.as_view(), name='api_register'),       # yangi userni owner roli bilan royxatdan otkazish
    path('api/login/', views.CustomLoginAPIView.as_view(), name='api_login'),          # usernam va paroli orqali refresh va acces token olish
    path('api/token/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),  # muddati tugagan acces tokenni refresh toke orqali token berish
    path('api/logout/', views.LogoutAPIView.as_view(), name='api_logout'),             # yuborilgan tokenni qora royxatga qoshadi
    path('api/me/', views.MeAPIView.as_view(), name='api_me'),                         # userning uzining malumotlarini olish
    path('api/users/', views.ShopEmployeesAPIView.as_view(), name='api_users'),        # ownerning do'konia tegishli xodimlar royxati
    path('api/shop/', views.MyShopAPIView.as_view(), name='api_my_shop'),              # ownerning dokonini olish
    path('api/shop/create/', views.ShopCreateAPIView.as_view(), name='api_shop_create'),  # dokon yaratish owner uchun
]