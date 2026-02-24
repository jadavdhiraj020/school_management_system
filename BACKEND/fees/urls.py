# fees/urls.py — REST API routes for fees module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import FeeStructureViewSet, FeePaymentViewSet

app_name = "fees_api"

router = DefaultRouter()
router.register(r"structures", FeeStructureViewSet, basename="feestructure")
router.register(r"payments", FeePaymentViewSet, basename="feepayment")

urlpatterns = [
    path("", include(router.urls)),
]
