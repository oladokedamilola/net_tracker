# sites/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Site
from .forms import SiteForm
from accounts.decorators import manager_required  # reuse decorator from accounts app


@login_required
def site_list(request):
    """
    List all sites.
    Accessible to all authenticated users.
    """
    sites = Site.objects.all()
    return render(request, "sites/site_list.html", {"sites": sites})


@login_required
def site_detail(request, pk):
    """
    Show details for a single site.
    Accessible to all authenticated users.
    """
    site = get_object_or_404(Site, pk=pk)
    return render(request, "sites/site_detail.html", {"site": site})


@login_required
@manager_required
def site_create(request):
    """
    Create a new site.
    Only accessible to managers.
    """
    if request.method == "POST":
        form = SiteForm(request.POST)
        if form.is_valid():
            site = form.save()
            messages.success(request, f"Site '{site.site_name}' created successfully.")
            return redirect("site_detail", pk=site.pk)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SiteForm()

    return render(request, "sites/site_form.html", {"form": form, "action": "Create"})


@login_required
@manager_required
def site_update(request, pk):
    """
    Update an existing site.
    Only accessible to managers.
    """
    site = get_object_or_404(Site, pk=pk)

    if request.method == "POST":
        form = SiteForm(request.POST, instance=site)
        if form.is_valid():
            site = form.save()
            messages.success(request, f"Site '{site.name}' updated successfully.")
            return redirect("site_detail", pk=site.pk)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SiteForm(instance=site)

    return render(request, "sites/site_form.html", {"form": form, "site": site, "action": "Update"})

@login_required
def site_delete(request, site_id):
    site = get_object_or_404(Site, id=site_id)
    if request.method == "POST":
        site.delete()
        return redirect("site_list")  # make sure you have a site list view
    return render(request, "sites/site_confirm_delete.html", {"site": site})