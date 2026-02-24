# accounts/api_users_urls.py — REST API routes for user management

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import UserViewSet

app_name = "accounts_api_users"

router = DefaultRouter()
router.register(r"", UserViewSet, basename="user")

urlpatterns = [
    path("", include(router.urls)),
]
