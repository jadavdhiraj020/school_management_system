from django.contrib import admin
from .models import Teacher


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = (
        "user", "employee_id", "department", "qualification",
        "joining_date", "is_deleted",
    )
    search_fields = ("user__username", "user__email", "employee_id")
    list_filter = ("department", "is_deleted")
    ordering = ("user__first_name",)
    readonly_fields = ("joining_date", "created_at", "updated_at")
    filter_horizontal = ("subjects",)
