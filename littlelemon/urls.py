from django.contrib import admin
from django.urls import path, include
from rest_framework.permissions import AllowAny
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from restaurant.admin_bootstrap import bootstrap_admin

urlpatterns = [
    path("admin/", admin.site.urls),
    path("_internal/bootstrap-admin/", bootstrap_admin, name="bootstrap-admin"),
    path("", include("restaurant.urls")),
    path("api/", include("restaurant.api_urls")),
    path(
        "api/schema/",
        SpectacularAPIView.as_view(permission_classes=[AllowAny]),
        name="schema",
    ),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema", permission_classes=[AllowAny]),
        name="swagger-ui",
    ),
]
