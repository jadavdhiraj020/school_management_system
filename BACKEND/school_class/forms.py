from django import forms
from academics.models import Class, Section
from teachers.models import Teacher
from academics.models import Subject


class ClassForm(forms.ModelForm):
    class Meta:
        model = Class
        fields = ["name", "class_teacher"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super(ClassForm, self).__init__(*args, **kwargs)
        self.fields["class_teacher"].queryset = Teacher.objects.order_by("user__first_name")
