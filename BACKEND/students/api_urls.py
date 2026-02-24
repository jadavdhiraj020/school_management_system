# students/api_urls.py — REST API routes for students module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import StudentViewSet, ParentViewSet

app_name = "students_api"

router = DefaultRouter()
router.register(r"parents", ParentViewSet, basename="parent")
router.register(r"profiles", StudentViewSet, basename="student")

urlpatterns = [
    path("", include(router.urls)),
]
