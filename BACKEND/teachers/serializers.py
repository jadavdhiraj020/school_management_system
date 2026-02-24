from rest_framework import serializers
from .models import Teacher
from accounts.serializers import UserSerializer
from academics.serializers import SubjectSerializer

class TeacherSerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source="user", read_only=True)
    subject_details = SubjectSerializer(source="subjects", many=True, read_only=True)

    class Meta:
        model = Teacher
        fields = "__all__"
