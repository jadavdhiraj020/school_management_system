from rest_framework import serializers
from .models import TimeSlot, Timetable


class TimeSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeSlot
        fields = "__all__"


class TimetableSerializer(serializers.ModelSerializer):
    class_name = serializers.CharField(source="class_ref.name", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    teacher_name = serializers.SerializerMethodField()
    academic_year_name = serializers.CharField(
        source="academic_year.name", read_only=True
    )
    time_slot_display = serializers.SerializerMethodField()

    class Meta:
        model = Timetable
        fields = "__all__"

    def get_teacher_name(self, obj):
        if obj.teacher and hasattr(obj.teacher, "user"):
            return obj.teacher.user.get_full_name() or obj.teacher.user.username
        return None

    def get_time_slot_display(self, obj):
        if obj.time_slot:
            return str(obj.time_slot)
        return None
