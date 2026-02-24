from django.contrib import admin
from .models import Exam, ExamResult


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("name", "exam_type", "class_ref", "subject", "exam_date", "total_marks")
    search_fields = ("name", "subject__name")
    list_filter = ("exam_type", "class_ref", "exam_date")
    ordering = ("-exam_date",)


@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ("student", "exam", "marks_obtained", "grade", "is_absent")
    search_fields = ("student__user__username", "exam__name")
    list_filter = ("grade", "is_absent", "exam")
    ordering = ("-created_at",)
