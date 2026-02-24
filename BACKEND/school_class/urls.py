from django.urls import path
from . import views

urlpatterns = [
    path("", views.ClassListView.as_view(), name="class_list"),
    path("create/", views.ClassCreateView.as_view(), name="class_create"),
    path("<uuid:pk>/", views.ClassDetailView.as_view(), name="class_detail"),
    path("<uuid:pk>/update/", views.ClassUpdateView.as_view(), name="class_update"),
    path("<uuid:pk>/delete/", views.ClassDeleteView.as_view(), name="class_delete"),
]
