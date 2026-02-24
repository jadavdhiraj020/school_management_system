from django.urls import path
from .views import (
    StudentListView,
    StudentDetailView,
    StudentCreateView,
    StudentUpdateView,
    StudentDeleteView,
)
from .views import home

urlpatterns = [
    path("home/", home, name="home"),
    path("", StudentListView.as_view(), name="student_list"),
    path("<uuid:pk>/", StudentDetailView.as_view(), name="student_detail"),
    path("create/", StudentCreateView.as_view(), name="student_create"),
    path("<uuid:pk>/update/", StudentUpdateView.as_view(), name="student_update"),
    path("<uuid:pk>/delete/", StudentDeleteView.as_view(), name="student_delete"),
]
