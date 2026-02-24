# assignments/urls.py — REST API routes for assignments module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import AssignmentViewSet, SubmissionViewSet

app_name = "assignments_api"

router = DefaultRouter()
router.register(r"assignments", AssignmentViewSet, basename="assignment")
router.register(r"submissions", SubmissionViewSet, basename="submission")

urlpatterns = [
    path("", include(router.urls)),
]
