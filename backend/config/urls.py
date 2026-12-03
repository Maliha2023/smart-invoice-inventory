from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health_check(_request):
    """Lightweight health check endpoint for cloud hosting and container platforms."""
    return JsonResponse({"status": "ok", "service": "smart-invoice-api"})


urlpatterns = [
    path("", health_check, name="root-health"),
    path("api/health/", health_check, name="api-health"),
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("inventory.urls")),
    path("api/", include("orders.urls")),
]
