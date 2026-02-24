from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "sender", "priority", "is_read", "created_at")
    search_fields = ("title", "message")
    list_filter = ("priority", "is_read")
    ordering = ("-created_at",)
    filter_horizontal = ("target_users",)
