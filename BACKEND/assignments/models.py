from django.db import models
from core.models import BaseModel


class Assignment(BaseModel):
    """
    Represents an assignment created by a teacher for a class.
    """
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    class_ref = models.ForeignKey(
        "academics.Class",
        on_delete=models.CASCADE,
        related_name="assignments",
    )
    subject = models.ForeignKey(
        "academics.Subject",
        on_delete=models.CASCADE,
        related_name="assignments",
    )
    teacher = models.ForeignKey(
        "teachers.Teacher",
        on_delete=models.CASCADE,
        related_name="assignments",
    )
    due_date = models.DateTimeField()
    file_attachment = models.FileField(
        upload_to="assignments/",
        null=True,
        blank=True,
        help_text="Optional file attachment for the assignment.",
    )
    max_marks = models.PositiveIntegerField(default=100)

    class Meta(BaseModel.Meta):
        verbose_name = "Assignment"
        verbose_name_plural = "Assignments"
        indexes = [
            models.Index(fields=["class_ref", "subject"]),
            models.Index(fields=["due_date"]),
        ]

    def __str__(self):
        return f"{self.title} - {self.subject} ({self.class_ref})"


class Submission(BaseModel):
    """
    Student submission for an assignment.
    """
    STATUS_CHOICES = [
        ("SUBMITTED", "Submitted"),
        ("GRADED", "Graded"),
        ("LATE", "Late"),
        ("MISSING", "Missing"),
    ]

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name="submissions",
    )
    student = models.ForeignKey(
        "students.Student",
        on_delete=models.CASCADE,
        related_name="submissions",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    file = models.FileField(
        upload_to="submissions/",
        null=True,
        blank=True,
    )
    text_response = models.TextField(
        blank=True,
        help_text="Text response for the assignment.",
    )
    marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
    )
    feedback = models.TextField(blank=True)
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default="SUBMITTED",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Submission"
        verbose_name_plural = "Submissions"
        constraints = [
            models.UniqueConstraint(
                fields=["assignment", "student"],
                name="unique_assignment_submission",
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.assignment.title} ({self.status})"
