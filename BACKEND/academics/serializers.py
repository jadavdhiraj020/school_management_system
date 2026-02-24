from rest_framework import serializers
from .models import School, AcademicYear, Class, Section, Subject, ClassTeacherSubject

class SchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = "__all__"

class AcademicYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = AcademicYear
        fields = "__all__"

class ClassSerializer(serializers.ModelSerializer):
    academic_year_name = serializers.CharField(source="academic_year.name", read_only=True)
    school_name = serializers.CharField(source="school.name", read_only=True)
    class_teacher_name = serializers.CharField(source="class_teacher.name", read_only=True)

    class Meta:
        model = Class
        fields = "__all__"

class SectionSerializer(serializers.ModelSerializer):
    class_name = serializers.CharField(source="class_ref.name", read_only=True)

    class Meta:
        model = Section
        fields = "__all__"

class SubjectSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source="school.name", read_only=True)

    class Meta:
        model = Subject
        fields = "__all__"

class ClassTeacherSubjectSerializer(serializers.ModelSerializer):
    class_name = serializers.CharField(source="class_ref.name", read_only=True)
    teacher_name = serializers.CharField(source="teacher.name", read_only=True)
    subject_name = serializers.CharField(source="subject.name", read_only=True)

    class Meta:
        model = ClassTeacherSubject
        fields = "__all__"
