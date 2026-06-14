from celery import shared_task


@shared_task
def notify_appointment_cancelled(appointment_id: int, cancelled_by: str):
    from .models import Notification
    from apps.consultations.models import Appointment
    from .services import NotificationService
    svc  = NotificationService()
    appt = Appointment.objects.get(id=appointment_id)
    if cancelled_by == "doctor":
        svc.send_push(
            user=appt.patient.user,
            title="Rendez-vous annulé",
            body=f"Le Dr {appt.doctor.full_name} a annulé votre RDV du {appt.appointment_date}.",
            data={"type": "appointment_cancelled", "appointment_id": appointment_id},
        )
    else:
        svc.send_push(
            user=appt.doctor.user,
            title="Rendez-vous annulé",
            body=f"{appt.patient.full_name} a annulé le RDV du {appt.appointment_date}.",
            data={"type": "appointment_cancelled", "appointment_id": appointment_id},
        )
