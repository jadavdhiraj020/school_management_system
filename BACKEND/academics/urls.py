# academics/urls.py — REST API routes for academics module

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import (
    SchoolViewSet, AcademicYearViewSet, ClassViewSet,
    SectionViewSet, SubjectViewSet, ClassTeacherSubjectViewSet
)

app_name = "academics_api"

router = DefaultRouter()
router.register(r"schools", SchoolViewSet, basename="school")
router.register(r"academic-years", AcademicYearViewSet, basename="academic-year")
router.register(r"classes", ClassViewSet, basename="class")
router.register(r"sections", SectionViewSet, basename="section")
router.register(r"subjects", SubjectViewSet, basename="subject")
router.register(r"class-teacher-subjects", ClassTeacherSubjectViewSet, basename="class-teacher-subject")

urlpatterns = [
    path("", include(router.urls)),
]
