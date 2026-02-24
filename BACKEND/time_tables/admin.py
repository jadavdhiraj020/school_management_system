from django.contrib import admin
from .models import TimeSlot, Timetable


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ("start_time", "end_time", "is_break")
    ordering = ("start_time",)


@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ("class_ref", "section", "day_of_week", "time_slot", "subject", "teacher")
    search_fields = ("class_ref__name", "subject__name")
    list_filter = ("day_of_week", "class_ref")
    ordering = ("day_of_week", "time_slot__start_time")
