"""Tests unitaires — Service Notifications."""
from django.test import TestCase
from unittest.mock import patch, MagicMock


def setup_user(phone="+237699008001"):
    from apps.users.models import Role, User
    r, _ = Role.objects.get_or_create(name="patient")
    return User.objects.create_user(
        phone=phone, password="pass", role=r, is_active=True)


class TestNotificationService(TestCase):

    def setUp(self):
        self.user = setup_user()

    def test_send_push_creates_notification_record(self):
        from apps.notifications.services import NotificationService
        svc = NotificationService()
        with patch("apps.notifications.services._firebase_initialized", False):
            notif = svc.send_push(
                user=self.user,
                title="Test",
                body="Corps de la notification",
                data={"type": "general"},
            )
        from apps.notifications.models import Notification
        self.assertTrue(Notification.objects.filter(
            user=self.user, title="Test").exists())

    def test_mark_all_read(self):
        from apps.notifications.models  import Notification
        from apps.notifications.services import NotificationService
        Notification.objects.create(
            user=self.user, type="general",
            title="Notif 1", body="body", is_read=False)
        Notification.objects.create(
            user=self.user, type="general",
            title="Notif 2", body="body", is_read=False)
        svc = NotificationService()
        svc.mark_all_read(self.user)
        unread = Notification.objects.filter(user=self.user, is_read=False).count()
        self.assertEqual(unread, 0)

    def test_send_push_with_inactive_firebase(self):
        """Doit créer la notification même sans Firebase configuré."""
        from apps.notifications.services import NotificationService
        svc   = NotificationService()
        notif = svc.send_push(
            user=self.user,
            title="Test Firebase",
            body="Test sans Firebase",
        )
        self.assertIsNotNone(notif)
        self.assertIsNotNone(notif.id)
