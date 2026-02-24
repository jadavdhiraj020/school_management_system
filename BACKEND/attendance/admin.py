from django.contrib import admin
from .models import Attendance


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("student", "class_ref", "section", "date", "status", "teacher")
    search_fields = ("student__user__username",)
    list_filter = ("status", "date", "class_ref")
    ordering = ("-date",)
    readonly_fields = ("created_at", "updated_at")
