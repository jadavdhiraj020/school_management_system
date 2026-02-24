from django.db import models
from core.models import BaseModel


class Exam(BaseModel):
    """
    Represents an examination event.
    """
    EXAM_TYPE_CHOICES = [
        ("UNIT_TEST", "Unit Test"),
        ("MID_TERM", "Mid Term"),
        ("FINAL", "Final Exam"),
        ("PRACTICAL", "Practical"),
        ("ASSIGNMENT", "Assignment"),
    ]

    name = models.CharField(
        max_length=200,
        help_text="Exam name (e.g., 'Mid Term Exam 2025').",
    )
    exam_type = models.CharField(
        max_length=20,
        choices=EXAM_TYPE_CHOICES,
        default="UNIT_TEST",
    )
    class_ref = models.ForeignKey(
        "academics.Class",
        on_delete=models.CASCADE,
        related_name="exams",
    )
    subject = models.ForeignKey(
        "academics.Subject",
        on_delete=models.CASCADE,
        related_name="exams",
    )
    academic_year = models.ForeignKey(
        "academics.AcademicYear",
        on_delete=models.CASCADE,
        related_name="exams",
        null=True,
        blank=True,
    )
    exam_date = models.DateField()
    total_marks = models.PositiveIntegerField(default=100)
    passing_marks = models.PositiveIntegerField(default=33)
    description = models.TextField(blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = "Exam"
        verbose_name_plural = "Exams"
        indexes = [
            models.Index(fields=["class_ref", "subject"]),
            models.Index(fields=["exam_date"]),
        ]

    def __str__(self):
        return f"{self.name} - {self.subject} ({self.class_ref})"


class ExamResult(BaseModel):
    """
    Stores individual student results for an exam.
    """
    GRADE_CHOICES = [
        ("A+", "A+"), ("A", "A"), ("B+", "B+"), ("B", "B"),
        ("C+", "C+"), ("C", "C"), ("D", "D"), ("F", "Fail"),
    ]

    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name="results",
    )
    student = models.ForeignKey(
        "students.Student",
        on_delete=models.CASCADE,
        related_name="exam_results",
    )
    marks_obtained = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0,
    )
    grade = models.CharField(
        max_length=5,
        choices=GRADE_CHOICES,
        blank=True,
    )
    remarks = models.TextField(blank=True)
    is_absent = models.BooleanField(default=False)

    class Meta(BaseModel.Meta):
        verbose_name = "Exam Result"
        verbose_name_plural = "Exam Results"
        constraints = [
            models.UniqueConstraint(
                fields=["exam", "student"],
                name="unique_exam_student_result",
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.exam} ({self.marks_obtained})"

    def calculate_grade(self):
        """Auto-calculate grade based on percentage."""
        if self.is_absent:
            self.grade = "F"
            return
        percentage = (self.marks_obtained / self.exam.total_marks) * 100
        if percentage >= 90:
            self.grade = "A+"
        elif percentage >= 80:
            self.grade = "A"
        elif percentage >= 70:
            self.grade = "B+"
        elif percentage >= 60:
            self.grade = "B"
        elif percentage >= 50:
            self.grade = "C+"
        elif percentage >= 40:
            self.grade = "C"
        elif percentage >= 33:
            self.grade = "D"
        else:
            self.grade = "F"

    def save(self, *args, **kwargs):
        self.calculate_grade()
        super().save(*args, **kwargs)
