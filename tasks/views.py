from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task
from .forms import TaskForm


@login_required
def task_list(request):
    """List tasks for managers or assigned tasks for technicians."""
    if request.user.role == "manager":
        tasks = Task.objects.select_related("technician", "site").all().order_by('-created_at')
    else:  # Technician
        tasks = Task.objects.select_related("technician", "site").filter(technician__user=request.user).order_by('-created_at')

    # Stats for dashboard cards
    open_tasks_count = tasks.filter(status__in=['pending', 'in_progress']).count()  # updated
    completed_tasks_count = tasks.filter(status='completed').count()

    # Get the current status filter if applied
    status_filter = request.GET.get("status")
    if status_filter:
        tasks = tasks.filter(status=status_filter)

    context = {
        "tasks": tasks,
        "open_tasks_count": open_tasks_count,
        "completed_tasks_count": completed_tasks_count,
        "status_filter": status_filter,
    }
    return render(request, "tasks/task_list.html", context)


from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task, TaskReport
from .forms import TaskReportForm

@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task.objects.select_related("technician", "site"), pk=pk)

    # Restrict technicians to their own tasks
    if request.user.role == "technician" and task.technician.user != request.user:
        messages.error(request, "Unauthorized access.")
        return redirect("task_list")

    report_form = None
    if request.method == "POST" and request.user.role == "technician":
        report_form = TaskReportForm(request.POST)
        if report_form.is_valid():
            report = report_form.save(commit=False)
            report.task = task
            report.technician = task.technician
            report.save()
            task.status = "completed"
            task.save(update_fields=["status"])
            messages.success(request, "Task marked as completed with report.")
            return redirect("task_detail", pk=task.pk)
    else:
        report_form = TaskReportForm()

    context = {
        "task": task,
        "report_form": report_form,
    }
    return render(request, "tasks/task_detail.html", context)

from notifications.utils import create_notification
from django.urls import reverse

@login_required
def task_create(request):
    """Create a new task (managers only)."""
    if request.user.role != "manager":
        messages.error(request, "Only managers can create tasks.")
        return redirect("task_list")

    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save()
            messages.success(request, f"Task '{task.title}' created successfully.")

            # Notify assigned technician
            if task.technician:
                create_notification(
                    actor=request.user,
                    recipient=task.technician.user,
                    message=f"You have been assigned a new task: '{task.title}'",
                    link=reverse("task_detail", args=[task.pk]),
                    notification_type="task_assigned"
                )

            return redirect("task_list")
    else:
        form = TaskForm()

    return render(request, "tasks/task_form.html", {"form": form, "form_title": "Create Task"})



@login_required
def task_update(request, pk):
    """Update an existing task. Managers can edit all, technicians only their own tasks."""
    task = get_object_or_404(Task, pk=pk)

    if request.user.role == "technician" and task.technician.user != request.user:
        messages.error(request, "Unauthorized access.")
        return redirect("task_list")

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            task = form.save()
            messages.success(request, f"Task '{task.title}' updated successfully.")

            # Notify technician if manager updated the task
            if request.user.role == "manager" and task.technician:
                create_notification(
                    actor=request.user,
                    recipient=task.technician.user,
                    message=f"The task '{task.title}' has been updated by your manager",
                    link=reverse("task_detail", args=[task.pk]),
                    notification_type="task_updated"
                )

            return redirect("task_detail", pk=task.pk)
    else:
        form = TaskForm(instance=task)

    return render(request, "tasks/task_form.html", {
        "form": form,
        "task": task,
        "form_title": f"Update Task: {task.title}"
    })

@login_required
def task_complete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.user.role != "technician" or task.technician.user != request.user:
        messages.error(request, "Unauthorized action.")
        return redirect("task_detail", pk=task.pk)

    if request.method == "POST":
        details = request.POST.get("details")
        if details:
            TaskReport.objects.create(task=task, technician=task.technician, details=details)
            task.status = "completed"
            task.save(update_fields=["status"])
            messages.success(request, "Task completed successfully.")

            # Notify manager
            manager_user = task.technician.manager.user if hasattr(task.technician, "manager") else None
            if manager_user:
                create_notification(
                    actor=request.user,
                    recipient=manager_user,
                    message=f"The task '{task.title}' has been completed by {request.user.get_full_name()}",
                    link=reverse("task_detail", args=[task.pk]),
                    notification_type="task_completed"
                )

        return redirect("task_detail", pk=task.pk)
