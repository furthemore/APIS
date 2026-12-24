from django.conf import settings
from django.contrib import admin
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from django.urls import include, path, re_path
from django.views.generic import RedirectView

admin.autodiscover()


@require_GET
@never_cache
def healthcheck(request):
    """Liveness/readiness check: returns 200 if the database is reachable."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        return JsonResponse({"status": "error"}, status=503)
    return JsonResponse({"status": "ok"})



urlpatterns = [
    path("healthcheck", healthcheck, name="healthcheck"),
    re_path(
        r"robots.txt",
        lambda x: HttpResponse(
            "User-Agent: *\n\nDisallow: /", content_type="text/plain"
        ),
        name="robots_file",
    ),
    path("registration/", include("registration.urls", namespace="registration")),
    re_path(r"^admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("", RedirectView.as_view(url="registration"), name="root"),
]

if settings.DEBUG:
    import debug_toolbar

    urlpatterns = [
        path("__debug__/", include(debug_toolbar.urls)),
    ] + urlpatterns
