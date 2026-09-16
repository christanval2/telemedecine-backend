import logging
import os
import requests
import firebase_admin
from firebase_admin import messaging, credentials
from django.conf import settings
from .models import Notification, PushToken

logger = logging.getLogger(__name__)

_firebase_initialized = False


def _init_firebase():
    global _firebase_initialized
    path = getattr(settings, "FIREBASE_CREDENTIALS_PATH", "")
    if not _firebase_initialized and path and path != "" and os.path.exists(path):
        try:
            cred = credentials.Certificate(path)
            firebase_admin.initialize_app(cred)
            _firebase_initialized = True
        except Exception as e:
            logger.error(f"Firebase init error: {e}")


class NotificationService:

    def __init__(self):
        _init_firebase()

    def send_push(self, user, title: str, body: str, data: dict = None):
        payload = data or {}
        notif = Notification.objects.create(
            user=user,
            type=payload.get("type", "general"),
            title=title,
            body=body,
            data=payload,
            sent_via=["database"],
        )

        tokens = list(PushToken.objects.filter(
            user=user, is_active=True).values_list("token", flat=True))
        if tokens:
            self.send_expo_push(tokens, title, body, payload)
            notif.sent_via = ["database", "push"]
            notif.save(update_fields=["sent_via"])

        if tokens and _firebase_initialized:
            self.send_firebase_push(tokens, title, body, payload)

        return notif

    def send_expo_push(self, tokens, title: str, body: str, data: dict = None):
        messages = []
        for token in tokens[:100]:
            messages.append({
                "to": token,
                "title": title,
                "body": body,
                "sound": "default",
                "data": {k: str(v) for k, v in (data or {}).items()},
            })
        if not messages:
            return

        try:
            response = requests.post(
                "https://exp.host/--/api/v2/push/send",
                json=messages,
                headers={"Content-Type": "application/json"},
                timeout=8,
            )
            response.raise_for_status()
            results = response.json().get("data", [])
            for token, result in zip(tokens, results):
                if result.get("status") == "error":
                    PushToken.objects.filter(token=token).update(is_active=False)
        except Exception as e:
            logger.error(f"Expo push error: {e}")

    def send_firebase_push(self, tokens, title: str, body: str, data: dict = None):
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
            for i, r in enumerate(response.responses):
                if not r.success:
                    PushToken.objects.filter(token=tokens[i]).update(is_active=False)
        except Exception as e:
            logger.error(f"FCM error: {e}")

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
