"""
CamerDoc — Service Email
"""
import logging
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger(__name__)


def send_welcome_email(user_email: str, first_name: str):
    try:
        send_mail(
            subject="Bienvenue sur CamerDoc 🏥",
            message=f"Bonjour {first_name},\n\nBienvenue sur CamerDoc, votre plateforme de télémédecine.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=True,
        )
    except Exception as e:
        logger.error(f"Erreur email bienvenue : {e}")


def send_appointment_confirmation(user_email: str, appointment_details: dict):
    try:
        body = (
            f"Votre rendez-vous est confirmé.\n\n"
            f"Médecin  : {appointment_details.get('doctor_name','')}\n"
            f"Date     : {appointment_details.get('date','')}\n"
            f"Heure    : {appointment_details.get('time','')}\n"
            f"Type     : {appointment_details.get('type','')}\n\n"
            f"Connectez-vous sur CamerDoc pour rejoindre la consultation."
        )
        send_mail(
            subject="Confirmation de rendez-vous — CamerDoc",
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            fail_silently=True,
        )
    except Exception as e:
        logger.error(f"Erreur email confirmation RDV : {e}")
