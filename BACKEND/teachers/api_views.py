from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from core.permissions import IsSchoolAdmin, IsOwnerOrAdmin
from .models import Teacher
from .serializers import TeacherSerializer

class TeacherViewSet(viewsets.ModelViewSet):
    queryset = Teacher.objects.select_related("user").prefetch_related("subjects")
    serializer_class = TeacherSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["department", "gender", "is_deleted"]
    search_fields = ["user__first_name", "user__last_name", "employee_id", "user__email"]
    ordering_fields = ["user__first_name", "joining_date"]
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ["list", "create", "destroy"]:
            return [IsAuthenticated(), IsSchoolAdmin()]
        elif self.action in ["retrieve", "update", "partial_update"]:
            return [IsAuthenticated(), IsOwnerOrAdmin()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()
