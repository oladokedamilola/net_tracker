# sites/models.py
from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

class Site(models.Model):
    REGION_CHOICES = [
        ("north", "North"),
        ("south", "South"),
        ("east", "East"),
        ("west", "West"),
        ("central", "Central"),
    ]

    site_name = models.CharField(max_length=150)
    site_code = models.CharField(max_length=50, unique=True)
    region = models.CharField(max_length=20, choices=REGION_CHOICES)
    location = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    
    # Add manager field
    manager = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sites_created')

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["site_name"]

    def __str__(self):
        return f"{self.site_name} ({self.site_code})"
