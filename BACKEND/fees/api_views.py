from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from core.permissions import IsAccountant, IsOwnerOrAdmin
from .models import FeeStructure, FeePayment
from .serializers import FeeStructureSerializer, FeePaymentSerializer


class FeeStructureViewSet(viewsets.ModelViewSet):
    queryset = FeeStructure.objects.select_related(
        "school", "class_ref", "academic_year"
    )
    serializer_class = FeeStructureSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["school", "class_ref", "academic_year", "fee_type"]
    search_fields = ["description"]
    ordering_fields = ["due_date", "amount"]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN", "ACCOUNTANT"):
            return qs
        if user.role == "STUDENT":
            return qs.filter(class_ref__students__user=user).distinct()
        if user.role == "PARENT":
            return qs.filter(class_ref__students__parent__user=user).distinct()
        return qs.none()

    def get_permissions(self):
        if self.action not in ["list", "retrieve"]:
            return [IsAuthenticated(), IsAccountant()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()


class FeePaymentViewSet(viewsets.ModelViewSet):
    queryset = FeePayment.objects.select_related("student__user", "fee_structure")
    serializer_class = FeePaymentSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["student", "fee_structure", "payment_method", "status"]
    search_fields = ["transaction_id", "remarks"]
    ordering_fields = ["payment_date", "amount_paid"]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN", "ACCOUNTANT"):
            return qs
        if user.role == "STUDENT":
            return qs.filter(student__user=user)
        if user.role == "PARENT":
            return qs.filter(student__parent__user=user)
        return qs.none()

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAccountant()]

    def perform_destroy(self, instance):
        instance.soft_delete()
