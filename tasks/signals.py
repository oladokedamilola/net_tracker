# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from django.urls import reverse
# from django.contrib.auth import get_user_model
# from .models import Task
# from notifications.models import Notification  # assuming you have a Notification model

# User = get_user_model()

# @receiver(post_save, sender=Task)
# def notify_task_assignment(sender, instance, created, **kwargs):
#     """
#     Notify the technician when a task is assigned.
#     Notify the manager when the task is marked as completed.
#     """
#     technician = instance.technician.user if instance.technician else None
#     manager = instance.site.manager if hasattr(instance.site, 'manager') else None

#     if created and technician:
#         # New task assigned
#         Notification.objects.create(
#             user=technician,
#             title="New Task Assigned",
#             message=f"You have been assigned a new task: {instance.title}",
#             link=reverse("task_detail", args=[instance.pk]),
#         )

#     elif not created:
#         # Check if task just marked as completed
#         if instance.status == "completed" and technician:
#             # Notify the manager
#             if manager:
#                 Notification.objects.create(
#                     user=manager.user,
#                     title="Task Completed",
#                     message=f"The task '{instance.title}' assigned to {technician.get_full_name()} has been completed.",
#                     link=reverse("task_detail", args=[instance.pk]),
#                 )
