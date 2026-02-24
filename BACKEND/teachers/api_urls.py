# teachers/api_urls.py — REST API routes for teachers module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import TeacherViewSet

app_name = "teachers_api"

router = DefaultRouter()
router.register(r"profiles", TeacherViewSet, basename="teacher")

urlpatterns = [
    path("", include(router.urls)),
]
