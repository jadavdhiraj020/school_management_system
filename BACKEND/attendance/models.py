from django.db import models
from core.models import BaseModel


class Attendance(BaseModel):
    """
    Tracks daily attendance for students.
    """
    STATUS_CHOICES = [
        ("PRESENT", "Present"),
        ("ABSENT", "Absent"),
        ("LATE", "Late"),
    ]

    student = models.ForeignKey(
        "students.Student",
        on_delete=models.CASCADE,
        related_name="attendances",
    )
    teacher = models.ForeignKey(
        "teachers.Teacher",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="marked_attendances",
        help_text="Teacher who marked attendance.",
    )
    class_ref = models.ForeignKey(
        "academics.Class",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attendances",
    )
    section = models.ForeignKey(
        "academics.Section",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="attendances",
    )
    date = models.DateField(db_index=True)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="PRESENT",
    )
    comments = models.TextField(blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = "Attendance"
        verbose_name_plural = "Attendance Records"
        constraints = [
            models.UniqueConstraint(
                fields=["student", "date"],
                name="unique_student_attendance_per_day",
            )
        ]
        indexes = [
            models.Index(fields=["student", "date"]),
            models.Index(fields=["class_ref", "date"]),
        ]

    def __str__(self):
        return f"{self.student} - {self.date} - {self.status}"
