from django.db import models
from core.models import BaseModel


class Student(BaseModel):
    """
    Student profile linked to a CustomUser account.
    """
    user = models.OneToOneField(
        "accounts.CustomUser",
        on_delete=models.CASCADE,
        related_name="student_profile",
        help_text="The user associated with this student.",
    )
    admission_number = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        help_text="Unique admission/roll number.",
    )
    date_of_birth = models.DateField(
        null=True,
        blank=True,
        help_text="Student's date of birth.",
    )
    gender = models.CharField(
        max_length=10,
        choices=[("MALE", "Male"), ("FEMALE", "Female"), ("OTHER", "Other")],
        blank=True,
    )
    blood_group = models.CharField(
        max_length=5,
        blank=True,
        choices=[
            ("A+", "A+"), ("A-", "A-"),
            ("B+", "B+"), ("B-", "B-"),
            ("AB+", "AB+"), ("AB-", "AB-"),
            ("O+", "O+"), ("O-", "O-"),
        ],
    )
    phone = models.CharField(
        max_length=15,
        blank=True,
        help_text="Student's phone number.",
    )
    address = models.TextField(
        blank=True,
        help_text="Home address of the student.",
    )
    enrollment_date = models.DateField(
        auto_now_add=True,
        help_text="Date when student was enrolled.",
    )
    class_ref = models.ForeignKey(
        "academics.Class",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
        help_text="The class this student is enrolled in.",
    )
    section = models.ForeignKey(
        "academics.Section",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
        help_text="The section this student belongs to.",
    )
    parent = models.ForeignKey(
        "Parent",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
        help_text="The parent of this student.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Student"
        verbose_name_plural = "Students"
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["admission_number"]),
            models.Index(fields=["class_ref"]),
        ]

    def __str__(self):
        return self.user.get_full_name() or self.user.username

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username


class Parent(BaseModel):
    """
    Parent profile linked to a CustomUser account.
    One parent can have multiple children (students).
    """
    user = models.OneToOneField(
        "accounts.CustomUser",
        on_delete=models.CASCADE,
        related_name="parent_profile",
        help_text="The user associated with this parent.",
    )
    phone = models.CharField(
        max_length=15,
        blank=True,
        help_text="Parent's phone number.",
    )
    address = models.TextField(
        blank=True,
        help_text="Home address of the parent.",
    )
    occupation = models.CharField(
        max_length=100,
        blank=True,
        help_text="Parent's occupation.",
    )
    relationship_type = models.CharField(
        max_length=20,
        choices=[
            ("FATHER", "Father"),
            ("MOTHER", "Mother"),
            ("GUARDIAN", "Guardian"),
        ],
        default="FATHER",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Parent"
        verbose_name_plural = "Parents"

    def __str__(self):
        return self.user.get_full_name() or self.user.username
