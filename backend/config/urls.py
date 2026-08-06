"""
URL configuration for the CampusUSA Pipeline Tracker backend.

Domain routes are included from each app's own urls.py (accounts/urls.py
for Story 1.1's login endpoint, and so on for each app added in later
epics) — config/urls.py itself stays a thin router, not a place where
route logic accumulates.
"""

from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health_check(request):
    """Trivial liveness check. No DB query on purpose — this must stay
    cheap and fast, since Railway (Story 0.3) polls it on every deploy."""
    return JsonResponse({"status": "ok", "service": "campususa-pipeline-tracker-api"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    path("api/auth/", include("accounts.urls")),
    path("api/", include("universities.urls")),
    path("api/", include("students.urls")),
]
