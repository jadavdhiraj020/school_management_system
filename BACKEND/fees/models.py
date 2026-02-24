from django.db import models
from core.models import BaseModel


class FeeStructure(BaseModel):
    """
    Defines the fee structure for a class within an academic year.
    """
    FEE_TYPE_CHOICES = [
        ("TUITION", "Tuition Fee"),
        ("TRANSPORT", "Transport Fee"),
        ("LAB", "Lab Fee"),
        ("LIBRARY", "Library Fee"),
        ("SPORTS", "Sports Fee"),
        ("EXAM", "Exam Fee"),
        ("OTHER", "Other"),
    ]

    school = models.ForeignKey(
        "academics.School",
        on_delete=models.CASCADE,
        related_name="fee_structures",
    )
    class_ref = models.ForeignKey(
        "academics.Class",
        on_delete=models.CASCADE,
        related_name="fee_structures",
    )
    academic_year = models.ForeignKey(
        "academics.AcademicYear",
        on_delete=models.CASCADE,
        related_name="fee_structures",
        null=True,
        blank=True,
    )
    fee_type = models.CharField(
        max_length=20,
        choices=FEE_TYPE_CHOICES,
        default="TUITION",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        help_text="Payment due date.",
    )
    description = models.TextField(blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = "Fee Structure"
        verbose_name_plural = "Fee Structures"
        constraints = [
            models.UniqueConstraint(
                fields=["school", "class_ref", "academic_year", "fee_type"],
                name="unique_fee_structure",
            )
        ]

    def __str__(self):
        return f"{self.get_fee_type_display()} - {self.class_ref} ({self.amount})"


class FeePayment(BaseModel):
    """
    Records payments made by students against fee structures.
    """
    PAYMENT_STATUS_CHOICES = [
        ("PAID", "Paid"),
        ("PENDING", "Pending"),
        ("PARTIAL", "Partial"),
        ("OVERDUE", "Overdue"),
    ]
    PAYMENT_METHOD_CHOICES = [
        ("CASH", "Cash"),
        ("ONLINE", "Online"),
        ("CHEQUE", "Cheque"),
        ("UPI", "UPI"),
        ("CARD", "Card"),
    ]

    student = models.ForeignKey(
        "students.Student",
        on_delete=models.CASCADE,
        related_name="fee_payments",
    )
    fee_structure = models.ForeignKey(
        FeeStructure,
        on_delete=models.CASCADE,
        related_name="payments",
    )
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )
    payment_date = models.DateField(auto_now_add=True)
    payment_method = models.CharField(
        max_length=10,
        choices=PAYMENT_METHOD_CHOICES,
        default="CASH",
    )
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="Transaction reference number.",
    )
    status = models.CharField(
        max_length=10,
        choices=PAYMENT_STATUS_CHOICES,
        default="PENDING",
    )
    remarks = models.TextField(blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = "Fee Payment"
        verbose_name_plural = "Fee Payments"
        indexes = [
            models.Index(fields=["student", "status"]),
            models.Index(fields=["payment_date"]),
        ]

    def __str__(self):
        return f"{self.student} - {self.fee_structure.get_fee_type_display()} ({self.status})"
