"""Signaux Django pour le module doctors."""
from django.db.models.signals import post_save
from django.dispatch           import receiver


@receiver(post_save, sender="doctors.DoctorProfile")
def on_doctor_verified(sender, instance, created, **kwargs):
    """
    Quand un médecin est vérifié, envoyer un email de bienvenue
    et activer son compte complètement.
    """
    if not created and instance.is_verified and instance.user.is_active:
        from core.utils.email import send_welcome_email
        if instance.user.email:
            send_welcome_email(instance.user.email, instance.first_name)
