# technicians/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.technician_list, name="technician_list"),
    path("<int:pk>/", views.technician_detail, name="technician_detail"),
]