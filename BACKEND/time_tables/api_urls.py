# time_tables/api_urls.py — REST API routes for timetable module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import (
    TimeSlotViewSet,
    TimetableViewSet,
    TimetableGenerateAPIView,
    TimetableDownloadAPIView,
)

app_name = "timetables_api"

router = DefaultRouter()
router.register(r"slots", TimeSlotViewSet, basename="timeslot")
router.register(r"schedules", TimetableViewSet, basename="timetable")

urlpatterns = [
    path("generate/", TimetableGenerateAPIView.as_view(), name="timetable-generate"),
    path("download/", TimetableDownloadAPIView.as_view(), name="timetable-download"),
    path("", include(router.urls)),
]
