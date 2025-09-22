# reports/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("dashboard/", views.dashboard, name="reports_dashboard"),
    path("technicians/", views.technician_report, name="technician_report"),
    path("sites/", views.site_report, name="site_report"),

    # CSV exports
    path("export/tasks/", views.export_tasks_csv, name="export_tasks_csv"),
    path("export/faults/", views.export_faults_csv, name="export_faults_csv"),
    path("export/technicians/", views.export_technicians_csv, name="export_technicians_csv"),
    path("export/sites/", views.export_sites_csv, name="export_sites_csv"),
]
