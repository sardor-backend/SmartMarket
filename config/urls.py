from django.contrib import admin
from django.urls import path, include
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions
from django.conf.urls.static import static
from config import settings

schema_view = get_schema_view(
    openapi.Info(
        title="SmartMarket API",
        default_version='v1',
        description="SmartMarket POS va do'kon boshqaruv tizimi API hujjatlari",
    ),
    public=False,
    permission_classes=[permissions.IsAdminUser],
)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('custom_auth.urls')),
    path('products/', include('products.urls')),
    path('sales/', include('sales.urls')),
    path('', include('dashboard.urls')),
    # swagger:
    path('swagger<format>/', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)