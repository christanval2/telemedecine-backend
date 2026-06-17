"""
CamerDoc — Service SMS
Supporte Twilio et Orange SMS API Cameroun
"""
import logging
from django.conf import settings

logger = logging.getLogger(__name__)


def send_sms(phone: str, message: str) -> bool:
    backend = getattr(settings, "SMS_BACKEND", "twilio")
    if backend == "test":
        logger.info(f"SMS TEST pour {phone} : {message}")
        return True
    if backend == "twilio":
        return _send_twilio(phone, message)
    elif backend == "orange":
        return _send_orange(phone, message)
    logger.warning(f"SMS backend inconnu : {backend}")
    return False


def send_otp_sms(phone: str, code: str) -> bool:
    message = f"[CamerDoc] Votre code de vérification est : {code}\nValide 10 minutes."
    return send_sms(phone, message)


def _send_twilio(phone: str, message: str) -> bool:
    try:
        from twilio.rest import Client
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        client.messages.create(
            body=message,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=phone,
        )
        logger.info(f"SMS Twilio envoyé à {phone}")
        return True
    except Exception as e:
        logger.error(f"Erreur SMS Twilio : {e}")
        return False


def _send_orange(phone: str, message: str) -> bool:
    try:
        import requests
        url     = "https://api.orange.com/smsmessaging/v1/outbound/tel%3A%2B237/requests"
        headers = {
            "Authorization": f"Bearer {settings.ORANGE_SMS_API_KEY}",
            "Content-Type":  "application/json",
        }
        payload = {
            "outboundSMSMessageRequest": {
                "address":             f"tel:{phone}",
                "senderAddress":       "tel:+237",
                "outboundSMSTextMessage": {"message": message},
            }
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        resp.raise_for_status()
        logger.info(f"SMS Orange envoyé à {phone}")
        return True
    except Exception as e:
        logger.error(f"Erreur SMS Orange : {e}")
        return False
