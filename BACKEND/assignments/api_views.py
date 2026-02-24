from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from core.permissions import IsTeacher, IsStudent, IsOwnerOrAdmin
from .models import Assignment, Submission
from .serializers import AssignmentSerializer, SubmissionSerializer


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.select_related(
        "class_ref", "subject", "teacher__user"
    )
    serializer_class = AssignmentSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["class_ref", "subject", "teacher"]
    search_fields = ["title", "description"]
    ordering_fields = ["due_date", "created_at"]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN"):
            return qs
        if user.role == "TEACHER":
            return qs.filter(teacher__user=user)
        if user.role == "STUDENT":
            return qs.filter(class_ref__students__user=user).distinct()
        if user.role == "PARENT":
            return qs.filter(class_ref__students__parent__user=user).distinct()
        return qs.none()

    def get_permissions(self):
        if self.action not in ["list", "retrieve"]:
            return [IsAuthenticated(), IsTeacher()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()


class SubmissionViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.select_related("assignment", "student__user")
    serializer_class = SubmissionSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["assignment", "student", "status"]
    ordering_fields = ["submitted_at", "marks"]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN"):
            return qs
        if user.role == "TEACHER":
            return qs.filter(assignment__teacher__user=user)
        if user.role == "STUDENT":
            return qs.filter(student__user=user)
        if user.role == "PARENT":
            return qs.filter(student__parent__user=user)
        return qs.none()

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated(), IsStudent()]
        elif self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsTeacher()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()
