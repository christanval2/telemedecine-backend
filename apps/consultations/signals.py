"""Signaux Django pour le module consultations."""
from django.db.models.signals import post_save
from django.dispatch           import receiver


@receiver(post_save, sender="consultations.Consultation")
def on_consultation_completed(sender, instance, created, **kwargs):
    """
    Quand une consultation est terminée :
    - Envoyer une notification au patient pour laisser un avis
    - Générer la facture si paiement en attente
    """
    if not created and instance.status == "completed":
        from apps.notifications.services import NotificationService
        svc = NotificationService()
        svc.send_push(
            user=instance.patient.user,
            title="Consultation terminée",
            body=f"Votre consultation avec {instance.doctor.full_name} est terminée. "
                 f"Laissez un avis !",
            data={"type": "consultation_completed", "consultation_id": instance.id},
        )
