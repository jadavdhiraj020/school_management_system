from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from core.permissions import IsTeacher
from .models import Attendance
from .serializers import AttendanceSerializer

class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.select_related("student__user", "class_ref", "section", "teacher__user")
    serializer_class = AttendanceSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ["student", "class_ref", "section", "date", "status"]
    ordering_fields = ["date"]
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        # We allow authenticated users to view attendance (with appropriate filtering in production)
        # However, only teachers or admins can create/update/destroy records.
        if self.action not in ["list", "retrieve"]:
            return [IsAuthenticated(), IsTeacher()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()
