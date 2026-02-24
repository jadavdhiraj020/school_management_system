from rest_framework import serializers
from .models import Student, Parent
from accounts.serializers import UserSerializer

class ParentSerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source="user", read_only=True)

    class Meta:
        model = Parent
        fields = "__all__"

class StudentSerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source="user", read_only=True)
    class_name = serializers.CharField(source="class_ref.name", read_only=True)
    section_name = serializers.CharField(source="section.name", read_only=True)
    parent_name = serializers.CharField(source="parent.user.get_full_name", read_only=True)

    class Meta:
        model = Student
        fields = "__all__"
