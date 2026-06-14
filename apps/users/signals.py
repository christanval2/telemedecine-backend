from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User
from apps.patients.models import PatientProfile
from apps.doctors.models import DoctorProfile
from apps.pharmacists.models import PharmacistProfile


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """Crée automatiquement le profil selon le rôle."""
    if not created:
        return
    role = instance.role.name
    if role == "patient":
        PatientProfile.objects.get_or_create(user=instance)
    elif role == "doctor":
        DoctorProfile.objects.get_or_create(user=instance)
    elif role == "pharmacist":
        PharmacistProfile.objects.get_or_create(user=instance)
