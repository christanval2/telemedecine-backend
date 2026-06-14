import logging
import os
import firebase_admin
from firebase_admin import messaging, credentials
from django.conf import settings
from .models import Notification, PushToken
import os as _os

logger = logging.getLogger(__name__)

# Initialiser Firebase une seule fois
_firebase_initialized = False

def _init_firebase():
    global _firebase_initialized
    path = getattr(settings, "FIREBASE_CREDENTIALS_PATH", "")
    if not _firebase_initialized and path and path != "" and os.path.exists(path):
        try:
            import os as _os
            cred = credentials.Certificate(path)
            firebase_admin.initialize_app(cred)
            _firebase_initialized = True
        except Exception as e:
            logger.error(f"Firebase init error: {e}")


class NotificationService:

    def __init__(self):
        _init_firebase()

    def send_push(self, user, title: str, body: str, data: dict = None):
        """Envoie une notification push via Firebase FCM."""
        # Sauvegarder en base
        notif = Notification.objects.create(
            user=user, type=data.get("type","general") if data else "general",
            title=title, body=body, data=data or {}, sent_via=["push"]
        )
        tokens = list(PushToken.objects.filter(
            user=user, is_active=True).values_list("token", flat=True))
        if not tokens or not _firebase_initialized:
            return notif
        try:
            message = messaging.MulticastMessage(
                tokens=tokens,
                notification=messaging.Notification(title=title, body=body),
                data={k: str(v) for k, v in (data or {}).items()},
                android=messaging.AndroidConfig(
                    priority="high",
                    notification=messaging.AndroidNotification(sound="default"),
                ),
                apns=messaging.APNSConfig(
                    payload=messaging.APNSPayload(
                        aps=messaging.Aps(sound="default", badge=1)
                    )
                ),
            )
            response = messaging.send_each_for_multicast(message)
            # Désactiver les tokens invalides
            for i, r in enumerate(response.responses):
                if not r.success:
                    PushToken.objects.filter(token=tokens[i]).update(is_active=False)
        except Exception as e:
            logger.error(f"FCM error: {e}")
        return notif

    def send_sms(self, phone: str, message: str):
        """Envoie un SMS via Twilio."""
        from core.utils.sms import send_sms
        send_sms(phone, message)

    def send_bulk_push(self, users, title: str, body: str, data: dict = None):
        """Notification de masse (alertes épidémiques)."""
        for user in users:
            self.send_push(user, title, body, data)

    def mark_all_read(self, user):
        Notification.objects.filter(user=user, is_read=False).update(is_read=True)
