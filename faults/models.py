# faults/models.py
from django.db import models
from tasks.models import Task
from sites.models import Site 

from django.conf import settings

class Fault(models.Model):
    STATUS_CHOICES = [
        ("open", "Open"),
        ("in_progress", "In Progress"),
        ("resolved", "Resolved"),
    ]

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="faults")
    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="faults")  # Added site
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # <-- New field to track creator
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="faults_reported"
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Fault in {self.task.title} - {self.status}"
