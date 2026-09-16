from celery import shared_task


@shared_task
def notify_appointment_created(appointment_id: int):
    from .services import NotificationService
    from apps.consultations.models import Appointment
    svc = NotificationService()
    appt = Appointment.objects.get(id=appointment_id)
    svc.send_push(
        user=appt.doctor.user,
        title="Nouveau rendez-vous",
        body=f"{appt.patient.full_name} a demandé un RDV le {appt.appointment_date} à {appt.start_time}.",
        data={"type": "appointment_confirmed", "appointment_id": appointment_id},
    )


@shared_task
def notify_appointment_cancelled(appointment_id: int, cancelled_by: str):
    from .models import Notification
    from apps.consultations.models import Appointment
    from .services import NotificationService
    svc = NotificationService()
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


@shared_task
def notify_consultation_started(consultation_id: int):
    from .services import NotificationService
    from apps.consultations.models import Consultation
    consultation = Consultation.objects.get(id=consultation_id)
    NotificationService().send_push(
        user=consultation.patient.user,
        title="Consultation démarrée",
        body=f"Le Dr {consultation.doctor.full_name} a démarré la consultation.",
        data={"type": "consultation_started", "consultation_id": consultation_id},
    )


@shared_task
def notify_consultation_ended(consultation_id: int):
    from .services import NotificationService
    from apps.consultations.models import Consultation
    consultation = Consultation.objects.get(id=consultation_id)
    NotificationService().send_push(
        user=consultation.patient.user,
        title="Consultation terminée",
        body="Votre consultation est terminée. Vous pouvez consulter le résumé dans CamerDoc.",
        data={"type": "consultation_ended", "consultation_id": consultation_id},
    )


@shared_task
def notify_prescription_created(prescription_id: int):
    from .services import NotificationService
    from apps.prescriptions.models import Prescription
    prescription = Prescription.objects.get(id=prescription_id)
    NotificationService().send_push(
        user=prescription.patient.user,
        title="Ordonnance prête",
        body=f"Le Dr {prescription.doctor.full_name} a créé une ordonnance.",
        data={"type": "prescription_ready", "prescription_id": prescription_id},
    )
