from django.contrib import admin
from .models import Fault


@admin.register(Fault)
class FaultAdmin(admin.ModelAdmin):
    list_display = ("task", "status", "created_at", "updated_at")
    list_filter = ("status", "created_at")
    search_fields = ("task__title", "description")