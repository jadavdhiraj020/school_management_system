from django.urls import path
from .views import (
    TeacherListView,
    TeacherCreateView,
    TeacherDetailView,
    TeacherUpdateView,
    TeacherDeleteView,
)

urlpatterns = [
    path("", TeacherListView.as_view(), name="teacher_list"),  # Basic CRUD Operations
    path("add/", TeacherCreateView.as_view(), name="teacher_create"),
    path("<uuid:pk>/", TeacherDetailView.as_view(), name="teacher_detail"),
    path("<uuid:pk>/update/", TeacherUpdateView.as_view(), name="teacher_update"),
    path("<uuid:pk>/delete/", TeacherDeleteView.as_view(), name="teacher_delete"),
]
