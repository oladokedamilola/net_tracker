from django.contrib import admin
from .models import Site


@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    list_display = ("site_name", "site_code", "region", "location", "created_at")
    search_fields = ("site_name", "site_code", "location")
    list_filter = ("region",)