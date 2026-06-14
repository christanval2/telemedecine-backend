"""Signaux Django pour le module patients."""
from django.db.models.signals import post_save
from django.dispatch           import receiver


@receiver(post_save, sender="patients.PatientProfile")
def on_patient_profile_updated(sender, instance, created, **kwargs):
    """Met à jour le BMI automatiquement quand poids/taille changent."""
    if not created and instance.height_cm and instance.weight_kg:
        h   = float(instance.height_cm) / 100
        bmi = round(float(instance.weight_kg) / (h * h), 1)
        if bmi != instance.bmi:
            # Éviter la récursion infinie
            PatientProfile = sender
            PatientProfile.objects.filter(pk=instance.pk).update(bmi=bmi)
