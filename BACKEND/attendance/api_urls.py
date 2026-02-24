# attendance/api_urls.py — REST API routes for attendance module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import AttendanceViewSet

app_name = "attendance_api"

router = DefaultRouter()
router.register(r"records", AttendanceViewSet, basename="attendance")

urlpatterns = [
    path("", include(router.urls)),
]
