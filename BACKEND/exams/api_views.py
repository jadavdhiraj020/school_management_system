from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from core.permissions import IsTeacher
from .models import Exam, ExamResult
from .serializers import ExamSerializer, ExamResultSerializer


class ExamViewSet(viewsets.ModelViewSet):
    queryset = Exam.objects.select_related("class_ref", "subject", "academic_year")
    serializer_class = ExamSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["class_ref", "subject", "exam_type", "academic_year"]
    search_fields = ["name", "description"]
    ordering_fields = ["exam_date", "created_at"]
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action not in ["list", "retrieve"]:
            return [IsAuthenticated(), IsTeacher()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()


class ExamResultViewSet(viewsets.ModelViewSet):
    queryset = ExamResult.objects.select_related("exam", "student__user")
    serializer_class = ExamResultSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["exam", "student", "grade", "is_absent"]
    ordering_fields = ["marks_obtained", "created_at"]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN"):
            return qs
        if user.role == "STUDENT":
            return qs.filter(student__user=user)
        if user.role == "PARENT":
            return qs.filter(student__parent__user=user)
        if user.role == "TEACHER":
            return qs.filter(
                exam__subject__subject_class_teachers__teacher__user=user
            ).distinct()
        return qs.none()

    def get_permissions(self):
        if self.action not in ["list", "retrieve"]:
            return [IsAuthenticated(), IsTeacher()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()
