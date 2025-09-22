# notifications/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.notifications_list, name="notifications_list"),
    path("mark-read/<int:pk>/", views.mark_notification_read, name="mark_notification_read"),

]
