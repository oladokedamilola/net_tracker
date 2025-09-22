# sites/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.site_list, name="site_list"),
    path("<int:pk>/", views.site_detail, name="site_detail"),
    path("create/", views.site_create, name="site_create"),
    path("<int:pk>/edit/", views.site_update, name="site_update"),    
    path("<int:site_id>/delete/", views.site_delete, name="site_delete"),

]   
