# exams/urls.py — REST API routes for exams module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import ExamViewSet, ExamResultViewSet

app_name = "exams_api"

router = DefaultRouter()
router.register(r"exams", ExamViewSet, basename="exam")
router.register(r"results", ExamResultViewSet, basename="examresult")

urlpatterns = [
    path("", include(router.urls)),
]
