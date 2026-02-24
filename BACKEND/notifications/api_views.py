from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from core.permissions import IsSchoolAdmin
from .models import Notification
from .serializers import NotificationSerializer

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.select_related("sender")
    serializer_class = NotificationSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["priority", "is_read"]
    search_fields = ["title", "message"]
    ordering_fields = ["created_at"]
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action not in ["list", "retrieve", "mark_read"]:
            return [IsAuthenticated(), IsSchoolAdmin()]
        return super().get_permissions()

    def perform_destroy(self, instance):
        instance.soft_delete()

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({"status": "Notification marked as read"})
