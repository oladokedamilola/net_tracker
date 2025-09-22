# accounts/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, ManagerProfile
from technicians.models import Technician   


@receiver(post_save, sender=User)
def create_role_profile(sender, instance, created, **kwargs):
    if created:
        if instance.role == User.ROLE_MANAGER:
            ManagerProfile.objects.create(user=instance)
        elif instance.role == User.ROLE_TECH:
            Technician.objects.create(user=instance, technician_id=f"T-{instance.id:05d}")
