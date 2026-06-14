"""Tâches Celery asynchrones pour le module IA."""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def analyze_symptoms_async(self, session_id: int):
    """Relance une analyse de symptômes en arrière-plan si elle a échoué."""
    try:
        from .models   import AISymptomSession
        from .services import AIService
        session = AISymptomSession.objects.get(id=session_id)
        if session.ai_raw_output:
            return "Déjà analysé"
        svc    = AIService()
        result = svc.analyze_symptoms(
            patient=session.patient,
            symptoms_text=session.symptoms_text,
            context=session.context_data,
        )
        logger.info(f"Analyse async session #{session_id} terminée")
        return result
    except Exception as exc:
        logger.error(f"Erreur analyse async #{session_id}: {exc}")
        raise self.retry(exc=exc, countdown=30)


@shared_task
def cleanup_old_medical_images():
    """Supprime les images médicales de plus de 12 mois non associées à une analyse."""
    from django.utils import timezone
    from datetime    import timedelta
    from .models     import MedicalImage, AIImageAnalysis

    cutoff = timezone.now() - timedelta(days=365)
    orphans = MedicalImage.objects.filter(
        created_at__lt=cutoff
    ).exclude(
        id__in=AIImageAnalysis.objects.values_list("image_id", flat=True)
    )
    count = orphans.count()
    orphans.delete()
    logger.info(f"{count} images médicales orphelines supprimées")
    return f"{count} images supprimées"
