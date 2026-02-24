from django.db import models
from core.models import BaseModel


class School(BaseModel):
    """
    Represents a school entity. Supports multi-tenancy for SaaS.
    """
    name = models.CharField(max_length=255)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to="school_logos/", null=True, blank=True)
    admin = models.ForeignKey(
        "accounts.CustomUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="administered_schools",
        limit_choices_to={"role__in": ["SUPER_ADMIN", "SCHOOL_ADMIN"]},
        help_text="The admin user managing this school.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "School"
        verbose_name_plural = "Schools"

    def __str__(self):
        return self.name


class AcademicYear(BaseModel):
    """
    Represents an academic year/session for a school.
    """
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="academic_years",
    )
    name = models.CharField(
        max_length=50,
        help_text="e.g., '2025-2026'",
    )
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Whether this is the currently active academic year.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Academic Year"
        verbose_name_plural = "Academic Years"
        constraints = [
            models.UniqueConstraint(
                fields=["school", "name"],
                name="unique_school_academic_year",
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.school.name})"


class Class(BaseModel):
    """
    Represents a class/grade within a school.
    """
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="classes",
    )
    name = models.CharField(max_length=100)
    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name="classes",
        null=True,
        blank=True,
    )
    class_teacher = models.ForeignKey(
        "teachers.Teacher",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="managed_classes",
        help_text="The class teacher responsible for this class.",
    )
    ordering = models.PositiveIntegerField(
        default=0,
        help_text="Sort order for display.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Class"
        verbose_name_plural = "Classes"
        constraints = [
            models.UniqueConstraint(
                fields=["school", "name", "academic_year"],
                name="unique_class_per_school_year",
            )
        ]

    def __str__(self):
        return self.name


class Section(BaseModel):
    """
    Represents a section within a class (e.g., Class 10 - Section A).
    """
    class_ref = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name="sections",
    )
    name = models.CharField(
        max_length=10,
        help_text="e.g., 'A', 'B', 'C'",
    )
    max_students = models.PositiveIntegerField(
        default=40,
        help_text="Maximum number of students in this section.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Section"
        verbose_name_plural = "Sections"
        constraints = [
            models.UniqueConstraint(
                fields=["class_ref", "name"],
                name="unique_section_per_class",
            )
        ]

    def __str__(self):
        return f"{self.class_ref.name} - {self.name}"


class Subject(BaseModel):
    """
    Represents a subject taught in the school.
    """
    name = models.CharField(max_length=100)
    code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Subject code (e.g., 'MATH101').",
    )
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="subjects",
        null=True,
        blank=True,
    )
    is_elective = models.BooleanField(
        default=False,
        help_text="Whether this subject is an elective.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Subject"
        verbose_name_plural = "Subjects"
        constraints = [
            models.UniqueConstraint(
                fields=["school", "name"],
                name="unique_subject_per_school",
            )
        ]

    def __str__(self):
        return self.name


class ClassTeacherSubject(BaseModel):
    """
    Through model linking Class, Teacher, and Subject.
    Defines which teacher teaches which subject for which class.
    """
    class_ref = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name="class_teacher_subjects",
    )
    teacher = models.ForeignKey(
        "teachers.Teacher",
        on_delete=models.CASCADE,
        related_name="teacher_class_subjects",
    )
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="subject_class_teachers",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Class Teacher Subject Assignment"
        verbose_name_plural = "Class Teacher Subject Assignments"
        constraints = [
            models.UniqueConstraint(
                fields=["class_ref", "teacher", "subject"],
                name="unique_class_teacher_subject",
            )
        ]

    def __str__(self):
        return f"{self.class_ref} - {self.subject} by {self.teacher}"
