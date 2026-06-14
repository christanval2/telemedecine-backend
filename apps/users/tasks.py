from celery import shared_task
from django.utils import timezone


@shared_task
def cleanup_expired_otps():
    from .models import OTPCode
    deleted, _ = OTPCode.objects.filter(expires_at__lt=timezone.now()).delete()
    return f"{deleted} OTP expirés supprimés"


@shared_task
def send_otp_task(phone: str, code: str):
    from core.utils.sms import send_otp_sms
    send_otp_sms(phone, code)
