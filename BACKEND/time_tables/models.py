from django.db import models
from core.models import BaseModel
from django.core.exceptions import ValidationError


class TimeSlot(BaseModel):
    """
    Defines a time slot for timetable scheduling.
    """
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_break = models.BooleanField(default=False)

    class Meta(BaseModel.Meta):
        ordering = ["start_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["start_time", "end_time"],
                name="unique_timeslot",
            )
        ]

    def __str__(self):
        if self.is_break:
            return f"Break: {self.start_time.strftime('%I:%M %p')} - {self.end_time.strftime('%I:%M %p')}"
        return f"{self.start_time.strftime('%I:%M %p')} - {self.end_time.strftime('%I:%M %p')}"


class Timetable(BaseModel):
    """
    Maps class + time slot + day to a subject and teacher.
    """
    DAYS_OF_WEEK_CHOICES = [
        ("Monday", "Monday"),
        ("Tuesday", "Tuesday"),
        ("Wednesday", "Wednesday"),
        ("Thursday", "Thursday"),
        ("Friday", "Friday"),
        ("Saturday", "Saturday"),
    ]

    class_ref = models.ForeignKey(
        "academics.Class",
        on_delete=models.CASCADE,
        related_name="timetables",
    )
    section = models.ForeignKey(
        "academics.Section",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="timetables",
    )
    subject = models.ForeignKey(
        "academics.Subject",
        on_delete=models.CASCADE,
        related_name="timetables",
        null=True,
        blank=True,
    )
    teacher = models.ForeignKey(
        "teachers.Teacher",
        on_delete=models.CASCADE,
        related_name="timetables",
        null=True,
        blank=True,
    )
    time_slot = models.ForeignKey(
        TimeSlot,
        on_delete=models.CASCADE,
        related_name="timetable_entries",
    )
    day_of_week = models.CharField(
        max_length=10,
        choices=DAYS_OF_WEEK_CHOICES,
    )
    academic_year = models.ForeignKey(
        "academics.AcademicYear",
        on_delete=models.CASCADE,
        related_name="timetables",
        null=True,
        blank=True,
    )

    class Meta(BaseModel.Meta):
        ordering = ["day_of_week", "time_slot__start_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["class_ref", "time_slot", "day_of_week"],
                name="unique_class_timeslot_day",
            )
        ]

    def clean(self):
        if self.time_slot and not self.time_slot.is_break:
            # Check teacher conflict
            overlapping = Timetable.objects.filter(
                teacher=self.teacher,
                time_slot=self.time_slot,
                day_of_week=self.day_of_week,
            ).exclude(pk=self.pk)
            if overlapping.exists():
                raise ValidationError(
                    f"Teacher {self.teacher} is already assigned at this time."
                )

        if self.time_slot and self.time_slot.is_break:
            if self.subject or self.teacher:
                raise ValidationError(
                    "Break slots cannot be assigned subjects or teachers."
                )
        elif self.time_slot and not self.time_slot.is_break:
            if not (self.subject and self.teacher):
                raise ValidationError(
                    "Subject and Teacher are required for non-break slots."
                )

    def __str__(self):
        if self.time_slot and self.time_slot.is_break:
            return f"{self.day_of_week} - {self.time_slot} (Break)"
        subject_name = self.subject.name if self.subject else "N/A"
        teacher_name = self.teacher.name if self.teacher else "N/A"
        return f"{self.class_ref.name} - {subject_name} by {teacher_name} on {self.day_of_week}"
