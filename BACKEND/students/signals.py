# students/signals.py
# Backward-compatible signal — now uses academics models

from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Student
from academics.models import Subject


@receiver(post_save, sender=Student)
def assign_subjects_to_student(sender, instance, created, **kwargs):
    """
    Auto-assign default subjects to a student based on class name.
    This is a legacy signal kept for backward compatibility.
    """
    pass  # Subject assignment is now handled via ClassTeacherSubject in academics
