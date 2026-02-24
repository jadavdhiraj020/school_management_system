from django.contrib import admin
from django.urls import path, include, register_converter
from django.conf import settings
from django.conf.urls.static import static

# -- Django 5.1 + DRF drf_format_suffix Duplicate Monkey Patch --
from django.urls import converters

_original_register_converter = register_converter


def safe_register_converter(converter, type_name):
    if type_name in converters.get_converters():
        return
    _original_register_converter(converter, type_name)


converters.register_converter = safe_register_converter
import django.urls
import django.urls.converters

django.urls.converters.register_converter = safe_register_converter
django.urls.register_converter = safe_register_converter
# ---------------------------------------------------------------

urlpatterns = [
    path("admin/", admin.site.urls),
    # ── REST API endpoints (API-only backend) ──
    path("api/auth/", include("accounts.api_urls")),
    path("api/users/", include("accounts.api_users_urls")),
    path("api/academics/", include("academics.urls")),
    path("api/students/", include("students.api_urls")),
    path("api/teachers/", include("teachers.api_urls")),
    path("api/attendance/", include("attendance.api_urls")),
    path("api/exams/", include("exams.urls")),
    path("api/fees/", include("fees.urls")),
    path("api/assignments/", include("assignments.urls")),
    path("api/notifications/", include("notifications.urls")),
    path("api/timetables/", include("time_tables.api_urls")),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
