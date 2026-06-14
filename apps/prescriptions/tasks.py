from celery import shared_task
from django.utils import timezone
from datetime import timedelta


@shared_task
def send_medication_reminders():
    from .models import MedicationReminder, MedicationIntakeLog
    from apps.notifications.services import NotificationService
    svc  = NotificationService()
    now  = timezone.now()
    window_start = (now + timedelta(minutes=1)).time()
    window_end   = (now + timedelta(minutes=6)).time()
    reminders = MedicationReminder.objects.filter(
        is_active=True,
        reminder_time__gte=window_start,
        reminder_time__lte=window_end,
    )
    count = 0
    for reminder in reminders:
        day = now.weekday()
        if reminder.days_of_week and day not in reminder.days_of_week:
            continue
        if reminder.end_date and now.date() > reminder.end_date:
            continue
        scheduled = timezone.make_aware(
            timezone.datetime.combine(now.date(), reminder.reminder_time)
        )
        log, created = MedicationIntakeLog.objects.get_or_create(
            reminder=reminder, scheduled_at=scheduled,
            defaults={"status": "pending"}
        )
        if created:
            svc.send_push(
                user=reminder.patient.user,
                title="💊 Rappel médicament",
                body=f"Prenez votre {reminder.medication_name}",
                data={"type": "medication_reminder", "log_id": log.id},
            )
            count += 1
    return f"{count} rappels envoyés"


@shared_task
def expire_old_prescriptions():
    from .models import Prescription
    expired = Prescription.objects.filter(
        status="active", valid_until__lt=timezone.now().date()
    )
    count = expired.update(status="expired")
    return f"{count} ordonnances expirées"
