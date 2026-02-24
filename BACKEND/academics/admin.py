from django.contrib import admin
from .models import School, AcademicYear, Class, Section, Subject, ClassTeacherSubject


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "admin", "created_at")
    search_fields = ("name", "email")
    list_filter = ("created_at",)


@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = ("name", "school", "start_date", "end_date", "is_current")
    search_fields = ("name",)
    list_filter = ("school", "is_current")


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ("name", "school", "academic_year", "class_teacher", "ordering")
    search_fields = ("name",)
    list_filter = ("school", "academic_year")
    ordering = ("ordering", "name")


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("name", "class_ref", "max_students")
    search_fields = ("name",)
    list_filter = ("class_ref",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "school", "is_elective")
    search_fields = ("name", "code")
    list_filter = ("school", "is_elective")


@admin.register(ClassTeacherSubject)
class ClassTeacherSubjectAdmin(admin.ModelAdmin):
    list_display = ("class_ref", "teacher", "subject")
    search_fields = ("class_ref__name", "subject__name")
    list_filter = ("class_ref", "subject")
