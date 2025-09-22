from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Technician


@login_required
def technician_list(request):
    """
    List all technicians. Accessible only by managers.
    """
    if request.user.role != "manager":
        messages.error(request, "Unauthorized access")
        return redirect("dashboard")

    technicians = Technician.objects.select_related("user").all()
    return render(request, "technicians/technician_list.html", {"technicians": technicians})


@login_required
def technician_detail(request, pk):
    """
    Show public profile of a technician, along with all assigned tasks.
    Accessible only by managers.
    """
    if request.user.role != "manager":
        messages.error(request, "Unauthorized access")
        return redirect("dashboard")

    technician = get_object_or_404(
        Technician.objects.select_related("user"), pk=pk
    )

    # Fetch all tasks assigned to this technician, latest first
    tasks = technician.tasks.order_by('-created_at')  # Use related_name from Task model

    context = {
        "technician": technician,
        "tasks": tasks,
    }
    return render(request, "technicians/technician_detail.html", context)
