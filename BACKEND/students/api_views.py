from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from core.permissions import (
    IsSchoolAdmin,
    IsOwnerOrAdmin,
    IsParentOfStudent,
    IsTeacher,
    IsStudent,
    IsParent,
)
from .models import Student, Parent
from .serializers import StudentSerializer, ParentSerializer


class ParentViewSet(viewsets.ModelViewSet):
    queryset = Parent.objects.select_related("user")
    serializer_class = ParentSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["relationship_type", "is_deleted"]
    search_fields = ["user__first_name", "user__last_name", "user__email", "phone"]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN", "TEACHER"):
            return qs
        if user.role == "PARENT":
            return qs.filter(user=user)
        if user.role == "STUDENT":
            return qs.filter(children__user=user)
        return qs.none()

    def get_permissions(self):
        if self.action in ["list", "create", "destroy"]:
            return [IsAuthenticated(), IsSchoolAdmin()]
        elif self.action in ["retrieve", "update", "partial_update"]:
            return [IsAuthenticated(), IsOwnerOrAdmin()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related("user", "class_ref", "section", "parent")
    serializer_class = StudentSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["class_ref", "section", "gender", "is_deleted"]
    search_fields = [
        "user__first_name",
        "user__last_name",
        "admission_number",
        "user__email",
    ]
    ordering_fields = ["user__first_name", "enrollment_date"]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN"):
            return qs
        if user.role == "STUDENT":
            return qs.filter(user=user)
        if user.role == "PARENT":
            return qs.filter(parent__user=user)
        if user.role == "TEACHER":
            return qs.filter(class_ref__class_teacher__user=user).distinct()
        return qs.none()

    def get_permissions(self):
        if self.action in ["list", "create", "destroy"]:
            return [IsAuthenticated(), IsTeacher()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()
