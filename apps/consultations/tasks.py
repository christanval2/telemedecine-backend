from celery import shared_task
from django.utils import timezone
from datetime import timedelta


@shared_task
def send_appointment_reminders():
    from .models import Appointment
    from apps.notifications.services import NotificationService
    svc = NotificationService()
    window_start = timezone.now() + timedelta(hours=1)
    window_end   = window_start + timedelta(minutes=5)
    appts = Appointment.objects.filter(
        status="confirmed",
        reminder_sent=False,
        appointment_date=window_start.date(),
        start_time__gte=window_start.time(),
        start_time__lte=window_end.time(),
    )
    for appt in appts:
        svc.send_push(
            user=appt.patient.user,
            title="Rappel rendez-vous",
            body=f"Votre consultation avec {appt.doctor.full_name} est dans 1h.",
            data={"type": "appointment_reminder", "appointment_id": appt.id},
        )
        appt.reminder_sent = True
        appt.save(update_fields=["reminder_sent"])
    return f"{appts.count()} rappels envoyés"
