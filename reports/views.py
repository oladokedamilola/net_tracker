import csv
import json
from django.http import HttpResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from tasks.models import Task
from faults.models import Fault
from technicians.models import Technician
from sites.models import Site
from accounts.decorators import manager_required


@login_required
@manager_required
def dashboard(request):
    """Summary dashboard with counts and chart data"""

    # Summary counts
    total_tasks = Task.objects.count()
    completed_tasks = Task.objects.filter(status="completed").count()
    open_faults = Fault.objects.filter(~Q(status="resolved")).count()
    resolved_faults = Fault.objects.filter(status="resolved").count()
    technician_count = Technician.objects.count()
    site_count = Site.objects.count()

    # ===== Chart data preparation =====
    # Tasks by status
    tasks_status_qs = Task.objects.values("status").annotate(count=Count("id"))
    tasks_by_status = {entry["status"]: entry["count"] for entry in tasks_status_qs}

    # Faults by status
    faults_status_qs = Fault.objects.values("status").annotate(count=Count("id"))
    faults_by_status = {entry["status"]: entry["count"] for entry in faults_status_qs}

    # Tasks per technician
    technicians = Technician.objects.annotate(total_tasks=Count("tasks"))
    tasks_per_technician = {
        tech.user.get_full_name() if tech.user else tech.technician_id: tech.total_tasks
        for tech in technicians
    }

    # Tasks per site
    sites = Site.objects.annotate(total_tasks=Count("tasks"))
    tasks_per_site = {site.site_name: site.total_tasks for site in sites}

    context = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "open_faults": open_faults,
        "resolved_faults": resolved_faults,
        "technician_count": technician_count,
        "site_count": site_count,
        "tasks_by_status": json.dumps(tasks_by_status),
        "faults_by_status": json.dumps(faults_by_status),
        "tasks_per_technician": json.dumps(tasks_per_technician),
        "tasks_per_site": json.dumps(tasks_per_site),
    }

    return render(request, "reports/dashboard.html", context)


@login_required
@manager_required
def technician_report(request):
    """Report per technician with task/fault stats"""
    data = Technician.objects.annotate(
        total_tasks=Count("tasks"),
        completed_tasks=Count("tasks", filter=Q(tasks__status="completed")),
        open_faults=Count("tasks__faults", filter=~Q(tasks__faults__status="resolved")),
    )
    return render(request, "reports/technician_report.html", {"data": data})


@login_required
@manager_required
def site_report(request):
    """Report per site with task/fault stats"""
    data = Site.objects.annotate(
        total_tasks=Count("tasks"),
        open_faults=Count("tasks__faults", filter=~Q(tasks__faults__status="resolved")),
        resolved_faults=Count("tasks__faults", filter=Q(tasks__faults__status="resolved")),
    )
    return render(request, "reports/site_report.html", {"data": data})


# ===== CSV Exports =====

@login_required
@manager_required
def export_tasks_csv(request):
    """Export all tasks to CSV"""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="tasks_report.csv"'

    writer = csv.writer(response)
    writer.writerow(["Title", "Technician", "Site", "Status", "Priority", "Due Date"])

    for task in Task.objects.select_related("technician", "site"):
        writer.writerow([
            task.title,
            task.technician.technician_id if task.technician else "Unassigned",
            task.site.site_code if task.site else "N/A",
            task.status,
            task.priority,
            task.due_date,
        ])

    return response


@login_required
@manager_required
def export_faults_csv(request):
    """Export all faults to CSV"""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="faults_report.csv"'

    writer = csv.writer(response)
    writer.writerow(["Task", "Description", "Status", "Created At"])

    for fault in Fault.objects.select_related("task"):
        writer.writerow([fault.task.title, fault.description, fault.status, fault.created_at])

    return response


@login_required
@manager_required
def export_technicians_csv(request):
    """Export aggregated technician report to CSV"""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="technicians_report.csv"'

    writer = csv.writer(response)
    writer.writerow(["Technician", "Total Tasks", "Completed Tasks", "Open Faults"])

    data = Technician.objects.annotate(
        total_tasks=Count("tasks"),
        completed_tasks=Count("tasks", filter=Q(tasks__status="completed")),
        open_faults=Count("tasks__faults", filter=~Q(tasks__faults__status="resolved")),
    )

    for tech in data:
        writer.writerow([
            str(tech.user.get_full_name() if tech.user else tech.technician_id),
            tech.total_tasks,
            tech.completed_tasks,
            tech.open_faults,
        ])

    return response


@login_required
@manager_required
def export_sites_csv(request):
    """Export aggregated site report to CSV"""
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="sites_report.csv"'

    writer = csv.writer(response)
    writer.writerow(["Site", "Total Tasks", "Open Faults", "Resolved Faults"])

    data = Site.objects.annotate(
        total_tasks=Count("tasks"),
        open_faults=Count("tasks__faults", filter=~Q(tasks__faults__status="resolved")),
        resolved_faults=Count("tasks__faults", filter=Q(tasks__faults__status="resolved")),
    )

    for site in data:
        writer.writerow([
            site.site_name,
            site.total_tasks,
            site.open_faults,
            site.resolved_faults,
        ])

    return response
