# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from django.urls import reverse
# from django.contrib.auth import get_user_model
# from .models import Fault
# from notifications.models import Notification

# User = get_user_model()

# @receiver(post_save, sender=Fault)
# def notify_fault_creation(sender, instance, created, **kwargs):
#     """
#     Notify both the manager and the assigned technician when a fault is created.
#     """
#     if created:
#         # Notify manager
#         if instance.task.site.manager:
#             Notification.objects.create(
#                 recipient=site_manager,        
#                 title="New Fault",
#                 message=f"A new fault has been reported for task: {instance.task.title}",
#                 url=f"/faults/{instance.pk}/"    
#             )

#         # Notify assigned technician
#         if instance.task.technician:
#             Notification.objects.create(
#                 user=instance.task.technician.user,
#                 title="New Fault Reported",
#                 message=f"A new fault has been reported for your task '{instance.task.title}'.",
#                 link=reverse("fault_detail", args=[instance.pk]),
#             )
