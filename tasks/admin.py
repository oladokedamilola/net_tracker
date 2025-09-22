from django.contrib import admin
from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "site", "technician", "status", "priority", "due_date", "created_at")
    list_filter = ("status", "priority", "site__region")
    search_fields = ("title", "site__site_code", "technician__technician_id")