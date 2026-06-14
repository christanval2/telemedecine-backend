"""Tâches Celery pour le module pharmacies."""
from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task
def notify_low_stock():
    """Alerte les pharmaciens dont le stock est bas (≤ seuil d'alerte)."""
    from .models import DrugStock
    from apps.notifications.services import NotificationService

    svc    = NotificationService()
    stocks = DrugStock.objects.filter(
        is_available=True
    ).select_related("pharmacist__user", "medication")

    count = 0
    for stock in stocks:
        if stock.quantity <= stock.low_stock_alert:
            svc.send_push(
                user=stock.pharmacist.user,
                title="⚠️ Stock faible",
                body=f"{stock.medication.name_commercial} : "
                     f"{stock.quantity} unités restantes.",
                data={"type": "low_stock", "stock_id": stock.id},
            )
            count += 1
    return f"{count} alertes stock faible envoyées"


@shared_task
def expire_old_orders():
    """Annule les commandes en attente depuis plus de 24h."""
    from .models import DrugOrder
    from django.utils import timezone
    from datetime    import timedelta

    cutoff  = timezone.now() - timedelta(hours=24)
    expired = DrugOrder.objects.filter(
        status="pending", created_at__lt=cutoff
    )
    count   = expired.update(status="cancelled")
    return f"{count} commandes expirées annulées"


@shared_task
def update_drug_prices():
    """
    Placeholder pour une future mise à jour automatique des prix
    depuis une API nationale des médicaments.
    """
    logger.info("Mise à jour des prix médicaments — non encore implémentée")
    return "Skipped"
