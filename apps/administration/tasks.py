from celery import shared_task
from django.utils import timezone
from datetime import timedelta


@shared_task
def generate_daily_report():
    """Génère un rapport quotidien et le sauvegarde en base."""
    from django.db.models import Count, Sum
    from apps.consultations.models import Consultation
    from apps.payments.models import Transaction
    from apps.users.models import User
    from .models import AppSetting

    today     = timezone.now().date()
    yesterday = today - timedelta(days=1)

    consults = Consultation.objects.filter(created_at__date=yesterday).count()
    revenue  = Transaction.objects.filter(
        status="success", created_at__date=yesterday
    ).aggregate(Sum("amount"))["amount__sum"] or 0
    new_users = User.objects.filter(created_at__date=yesterday).count()

    report = {
        "date":          str(yesterday),
        "consultations": consults,
        "revenue_xaf":   str(revenue),
        "new_users":     new_users,
    }
    AppSetting.objects.update_or_create(
        key=f"daily_report_{yesterday}",
        defaults={"value": str(report), "description": "Rapport journalier automatique"},
    )
    return f"Rapport {yesterday} généré : {consults} consultations, {revenue} XAF"


@shared_task
def cleanup_old_logs():
    """Supprime les logs système de plus de 90 jours."""
    from .models import SystemLog
    cutoff  = timezone.now() - timedelta(days=90)
    deleted, _ = SystemLog.objects.filter(created_at__lt=cutoff).delete()
    return f"{deleted} logs supprimés"


@shared_task
def check_low_stock_alerts():
    """Alerte les pharmaciens dont le stock est bas."""
    from apps.pharmacies.models import DrugStock
    from apps.notifications.services import NotificationService
    svc    = NotificationService()
    stocks = DrugStock.objects.filter(
        quantity__lte=10, is_available=True
    ).select_related("pharmacist__user","medication")
    for stock in stocks:
        svc.send_push(
            user=stock.pharmacist.user,
            title="⚠️ Stock faible",
            body=f"{stock.medication.name_commercial} : {stock.quantity} unités restantes.",
            data={"type": "low_stock", "stock_id": stock.id},
        )
    return f"{stocks.count()} alertes stock faible envoyées"
