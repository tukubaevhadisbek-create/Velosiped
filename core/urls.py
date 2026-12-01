from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path,include
from rest_framework import permissions
from drf_yasg import openapi
from drf_yasg.views import get_schema_view

schema_view = get_schema_view(
    openapi.Info(
        title="TIPS-G API",
        default_version="v1",
        description="Документация API платформы TIPS-G",
    ),
    public=True,
    permission_classes=[
        permissions.AllowAny if settings.DEBUG
        else permissions.IsAdminUser
    ],
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", include("main.urls")),
    path("swagger/",schema_view.with_ui("swagger", cache_timeout=0),name="schema-swagger-ui",),
    
]
