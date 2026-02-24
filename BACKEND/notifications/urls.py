# notifications/urls.py — REST API routes for notifications module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import NotificationViewSet

app_name = "notifications_api"

router = DefaultRouter()
router.register(r"alerts", NotificationViewSet, basename="notification")

urlpatterns = [
    path("", include(router.urls)),
]
