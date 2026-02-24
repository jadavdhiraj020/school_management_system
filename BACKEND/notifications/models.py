from django.db import models
from core.models import BaseModel


class Notification(BaseModel):
    """
    System notifications — can target specific roles, users, or be broadcast to all.
    """
    PRIORITY_CHOICES = [
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("URGENT", "Urgent"),
    ]

    title = models.CharField(max_length=255)
    message = models.TextField()
    sender = models.ForeignKey(
        "accounts.CustomUser",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sent_notifications",
        help_text="User who sent this notification.",
    )
    target_roles = models.JSONField(
        default=list,
        blank=True,
        help_text="List of roles to target (e.g., ['STUDENT', 'PARENT']). Empty = all.",
    )
    target_users = models.ManyToManyField(
        "accounts.CustomUser",
        blank=True,
        related_name="received_notifications",
        help_text="Specific users to target. If empty, use target_roles for filtering.",
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="MEDIUM",
    )
    is_read = models.BooleanField(
        default=False,
        db_index=True,
    )
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        indexes = [
            models.Index(fields=["is_read", "priority"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_priority_display()})"
