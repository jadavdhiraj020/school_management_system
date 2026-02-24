from rest_framework import serializers
from .models import FeeStructure, FeePayment

class FeeStructureSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source="school.name", read_only=True)
    class_name = serializers.CharField(source="class_ref.name", read_only=True)
    academic_year_name = serializers.CharField(source="academic_year.name", read_only=True)

    class Meta:
        model = FeeStructure
        fields = "__all__"

class FeePaymentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.user.get_full_name", read_only=True)
    fee_type = serializers.CharField(source="fee_structure.get_fee_type_display", read_only=True)

    class Meta:
        model = FeePayment
        fields = "__all__"
