# faults/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.fault_list, name="fault_list"),
    path("<int:pk>/", views.fault_detail, name="fault_detail"),
    path("create/<int:task_id>/", views.fault_create, name="fault_create"),
    path("<int:pk>/edit/", views.fault_update, name="fault_update"),
    path('fault/<int:pk>/delete/', views.fault_delete, name='fault_delete'),

]