from django.urls import path
from subjects import views


urlpatterns = [
    path("", views.SubjectListView.as_view(), name="subject_list"),
    path("<uuid:pk>/", views.SubjectDetailView.as_view(), name="subject_detail"),
    path("create/", views.SubjectCreateView.as_view(), name="subject_create"),
    path("<uuid:pk>/update/", views.SubjectUpdateView.as_view(), name="subject_update"),
    path("<uuid:pk>/delete/", views.SubjectDeleteView.as_view(), name="subject_delete"),
]
