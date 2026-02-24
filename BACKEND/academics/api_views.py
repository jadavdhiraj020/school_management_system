from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from core.permissions import IsSchoolAdmin, IsSuperAdmin
from .models import School, AcademicYear, Class, Section, Subject, ClassTeacherSubject
from .serializers import (
    SchoolSerializer,
    AcademicYearSerializer,
    ClassSerializer,
    SectionSerializer,
    SubjectSerializer,
    ClassTeacherSubjectSerializer,
)


class BaseAcademicViewSet(viewsets.ModelViewSet):
    """Base ViewSet for academics to enforce permissions."""

    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action not in ["list", "retrieve"]:
            return [IsAuthenticated(), IsSchoolAdmin()]
        return super().get_permissions()


class SchoolViewSet(BaseAcademicViewSet):
    queryset = School.objects.all().order_by("name")
    serializer_class = SchoolSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "email", "phone"]
    ordering_fields = ["name", "created_at"]

    def perform_destroy(self, instance):
        instance.soft_delete()


class AcademicYearViewSet(BaseAcademicViewSet):
    queryset = AcademicYear.objects.select_related("school").order_by("-start_date")
    serializer_class = AcademicYearSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["school", "is_current"]
    search_fields = ["name"]

    def perform_destroy(self, instance):
        instance.soft_delete()


class ClassViewSet(BaseAcademicViewSet):
    queryset = Class.objects.select_related(
        "school", "academic_year", "class_teacher"
    ).order_by("ordering", "name")
    serializer_class = ClassSerializer
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["school", "academic_year", "class_teacher"]
    search_fields = ["name"]
    ordering_fields = ["ordering", "name"]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return qs.none()
        if user.role in ("SUPER_ADMIN", "SCHOOL_ADMIN"):
            return qs
        if user.role == "TEACHER":
            return qs.filter(class_teacher__user=user)
        return qs

    def perform_destroy(self, instance):
        instance.soft_delete()


class SectionViewSet(BaseAcademicViewSet):
    queryset = Section.objects.select_related("class_ref").order_by("name")
    serializer_class = SectionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["class_ref"]
    search_fields = ["name"]

    def perform_destroy(self, instance):
        instance.soft_delete()


class SubjectViewSet(BaseAcademicViewSet):
    queryset = Subject.objects.select_related("school").order_by("name")
    serializer_class = SubjectSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ["school", "is_elective"]
    search_fields = ["name", "code"]

    def perform_destroy(self, instance):
        instance.soft_delete()


class ClassTeacherSubjectViewSet(BaseAcademicViewSet):
    queryset = ClassTeacherSubject.objects.select_related(
        "class_ref", "teacher", "subject"
    ).order_by("class_ref__name")
    serializer_class = ClassTeacherSubjectSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["class_ref", "teacher", "subject"]

    def perform_destroy(self, instance):
        instance.soft_delete()
