from django import forms
from .models import Teacher


class TeacherForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = ["user", "date_of_birth", "gender", "phone", "address", "department", "qualification", "subjects"]
        widgets = {
            "user": forms.Select(attrs={"class": "form-control"}),
            "date_of_birth": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "gender": forms.Select(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Enter Phone Number"}),
            "address": forms.Textarea(attrs={"class": "form-control", "placeholder": "Enter Address"}),
            "department": forms.TextInput(attrs={"class": "form-control"}),
            "qualification": forms.TextInput(attrs={"class": "form-control"}),
            "subjects": forms.CheckboxSelectMultiple(),
        }
        labels = {
            "user": "Teacher (User)",
            "date_of_birth": "Date of Birth",
            "gender": "Gender",
            "phone": "Phone Number",
            "address": "Address",
            "department": "Department",
            "qualification": "Qualification",
            "subjects": "Subjects",
        }
