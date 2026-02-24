from django import forms
from .models import Student
from accounts.models import CustomUser


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["user", "date_of_birth", "gender", "phone", "address", "class_ref", "section"]
        widgets = {
            "user": forms.Select(attrs={"class": "form-control"}),
            "date_of_birth": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "gender": forms.Select(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter Phone Number"}),
            "address": forms.Textarea(attrs={"class": "form-control", "placeholder": "Enter Address"}),
            "class_ref": forms.Select(attrs={"class": "form-control"}),
            "section": forms.Select(attrs={"class": "form-control"}),
        }
        labels = {
            "user": "Student (User)",
            "date_of_birth": "Date of Birth",
            "gender": "Gender",
            "phone": "Phone Number",
            "address": "Address",
            "class_ref": "Class",
            "section": "Section",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show users not already linked to a student
        self.fields["user"].queryset = CustomUser.objects.filter(
            student_profile__isnull=True
        )
