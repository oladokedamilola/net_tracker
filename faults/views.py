from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from tasks.models import Task
from .models import Fault
from notifications.utils import create_notification
from django.urls import reverse
from .forms import FaultCreateForm, FaultUpdateForm


@login_required
def fault_list(request):
    # Only show faults created by the current user
    faults = Fault.objects.filter(reported_by=request.user)

    return render(request, "faults/fault_list.html", {"faults": faults})



@login_required
def fault_detail(request, pk):
    fault = get_object_or_404(Fault, pk=pk)

    # Technicians can only view their own tasks
    if request.user.role == "technician" and fault.task.technician.user != request.user:
        messages.error(request, "Unauthorized access.")
        return redirect("fault_list")

    # Determine if current user can edit/delete (must be the creator)
    can_edit_or_delete = fault.reported_by == request.user

    return render(request, "faults/fault_detail.html", {
        "fault": fault,
        "can_edit_or_delete": can_edit_or_delete
    })



@login_required
def fault_create(request, task_id=None):
    task = get_object_or_404(Task, id=task_id) if task_id else None

    # Technicians can only log faults for their own tasks
    if task and request.user.role == "technician":
        if not task.technician or task.technician.user != request.user:
            messages.error(request, "You can only log faults for your own tasks.")
            return redirect("fault_list")

    if request.method == "POST":
        form = FaultCreateForm(request.POST)
        if form.is_valid():
            fault = form.save(commit=False)
            if task:
                fault.task = task
                fault.site = task.site  # ensure site is set
            fault.reported_by = request.user
            fault.save()

            # Notify the site manager (if exists)
            manager_user = getattr(getattr(getattr(task, 'site', None), 'manager', None), 'user', None) if task else None
            if manager_user and manager_user != request.user:
                create_notification(
                    actor=request.user,
                    recipient=manager_user,
                    message=f"A new fault has been logged for task '{task.title}'",
                    link=reverse("fault_detail", args=[fault.pk]),
                    notification_type="fault_created"
                )

            # Notify the technician if a manager created the fault
            if task and task.technician and request.user.role == "manager":
                create_notification(
                    actor=request.user,
                    recipient=task.technician.user,
                    message=f"A new fault has been assigned to you for task '{task.title}'",
                    link=reverse("fault_detail", args=[fault.pk]),
                    notification_type="fault_created"
                )

            messages.success(request, "Fault logged successfully.")
            return redirect("fault_detail", pk=fault.pk)
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = FaultCreateForm(initial={"task": task} if task else None)

    return render(request, "faults/fault_form.html", {
        "form": form,
        "task": task,
        "fault": None,
    })


@login_required
def fault_update(request, pk):
    fault = get_object_or_404(Fault, pk=pk)

    # Only the creator of the fault can update it
    if fault.reported_by != request.user:
        messages.error(request, "Unauthorized access. Only the creator can update this fault.")
        return redirect("fault_list")

    if request.method == "POST":
        form = FaultUpdateForm(request.POST, instance=fault)
        if form.is_valid():
            form.save()

            # Notify the other party
            if request.user.role == "manager" and fault.task.technician:
                create_notification(
                    actor=request.user,
                    recipient=fault.task.technician.user,
                    message=f"The fault for task '{fault.task.title}' has been updated by your manager",
                    link=reverse("fault_detail", args=[fault.pk]),
                    notification_type="fault_updated"
                )
            elif request.user.role == "technician":
                manager_user = getattr(getattr(getattr(fault.task, 'technician', None), 'manager', None), 'user', None)
                if manager_user and manager_user != request.user:
                    create_notification(
                        actor=request.user,
                        recipient=manager_user,
                        message=f"The fault for task '{fault.task.title}' has been updated by the technician",
                        link=reverse("fault_detail", args=[fault.pk]),
                        notification_type="fault_updated"
                    )

            messages.success(request, "Fault updated successfully.")
            return redirect("fault_detail", pk=fault.pk)
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = FaultUpdateForm(instance=fault)

    return render(request, "faults/fault_update_form.html", {
        "form": form,
        "fault": fault,
        "task": fault.task,
    })




@login_required
def fault_delete(request, pk):
    """
    Delete a Fault object. Only the creator can delete.
    Redirects back to the task or fault list page after deletion.
    """
    fault = get_object_or_404(Fault, pk=pk)

    # Only the creator can delete
    if fault.reported_by != request.user:
        messages.error(request, "You do not have permission to delete this fault.")
        return redirect("fault_detail", pk=fault.pk)

    if request.method == "POST":
        task_id = fault.task.pk  # Save task id to redirect after deletion
        fault.delete()
        messages.success(request, "Fault deleted successfully.")
        return redirect("task_detail", pk=task_id)  # Redirect to task detail page

    # GET request should not be used for deletion
    messages.error(request, "Invalid request method.")
    return redirect("fault_detail", pk=fault.pk)
