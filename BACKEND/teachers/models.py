from django.db import models
from core.models import BaseModel


class Teacher(BaseModel):
    """
    Teacher profile linked to a CustomUser account.
    """
    user = models.OneToOneField(
        "accounts.CustomUser",
        on_delete=models.CASCADE,
        related_name="teacher_profile",
        help_text="The user associated with this teacher.",
    )
    employee_id = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        help_text="Unique employee ID.",
    )
    date_of_birth = models.DateField(
        null=True,
        blank=True,
        help_text="Teacher's date of birth.",
    )
    gender = models.CharField(
        max_length=10,
        choices=[("MALE", "Male"), ("FEMALE", "Female"), ("OTHER", "Other")],
        blank=True,
    )
    phone = models.CharField(
        max_length=15,
        blank=True,
        help_text="Teacher's phone number.",
    )
    address = models.TextField(
        blank=True,
        help_text="Home address of the teacher.",
    )
    department = models.CharField(
        max_length=100,
        blank=True,
        help_text="Department the teacher belongs to.",
    )
    qualification = models.CharField(
        max_length=200,
        blank=True,
        help_text="Highest qualification (e.g., M.Sc., B.Ed.).",
    )
    joining_date = models.DateField(
        auto_now_add=True,
        help_text="Date when teacher joined.",
    )
    subjects = models.ManyToManyField(
        "academics.Subject",
        related_name="teachers",
        blank=True,
        help_text="Subjects the teacher is qualified to teach.",
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Teacher"
        verbose_name_plural = "Teachers"
        indexes = [
            models.Index(fields=["user"]),
            models.Index(fields=["employee_id"]),
        ]

    @property
    def name(self):
        return self.user.get_full_name() or self.user.username

    def __str__(self):
        return self.user.get_full_name() or self.user.username
