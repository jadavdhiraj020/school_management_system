from django.contrib import admin
from .models import Assignment, Submission


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ("title", "class_ref", "subject", "teacher", "due_date", "max_marks")
    search_fields = ("title", "subject__name")
    list_filter = ("class_ref", "subject", "due_date")
    ordering = ("-due_date",)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("student", "assignment", "submitted_at", "marks", "status")
    search_fields = ("student__user__username", "assignment__title")
    list_filter = ("status",)
    ordering = ("-submitted_at",)
