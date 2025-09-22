from django.contrib import admin
from .models import Technician


@admin.register(Technician)
class TechnicianAdmin(admin.ModelAdmin):
    list_display = ("user", "technician_id", "contact_number", "specialty", "created_at")
    search_fields = ("user__first_name", "user__last_name", "technician_id", "contact_number")
    list_filter = ("specialty",)