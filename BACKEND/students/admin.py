from django.contrib import admin
from .models import Student, Parent


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "user", "admission_number", "class_ref", "section",
        "parent", "enrollment_date", "is_deleted",
    )
    search_fields = ("user__username", "user__email", "admission_number")
    list_filter = ("class_ref", "section", "gender", "is_deleted")
    ordering = ("user__first_name",)
    readonly_fields = ("enrollment_date", "created_at", "updated_at")


@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = (
        "user", "phone", "occupation", "relationship_type", "is_deleted",
    )
    search_fields = ("user__username", "user__email", "phone")
    list_filter = ("relationship_type", "is_deleted")
