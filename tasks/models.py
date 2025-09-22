# tasks/models.py
from django.db import models
from django.conf import settings
from technicians.models import Technician
from sites.models import Site


class Task(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
    ]

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
    ]

    site = models.ForeignKey(Site, on_delete=models.CASCADE, related_name="tasks")
    technician = models.ForeignKey(Technician, on_delete=models.SET_NULL, null=True, related_name="tasks")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default="medium")
    due_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} - {self.site.site_code} ({self.status})"
    
    
    
class TaskReport(models.Model):
    task = models.OneToOneField(Task, on_delete=models.CASCADE, related_name="report")
    technician = models.ForeignKey('technicians.Technician', on_delete=models.CASCADE)
    details = models.TextField()
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report for {self.task.title} by {self.technician}"
