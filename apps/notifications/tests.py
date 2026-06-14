"""Tests — Module Notifications."""
from django.test import TestCase
from rest_framework.test import APIClient


def setup_user(phone="+237699005001", role="patient"):
    from apps.users.models import Role, User
    r, _ = Role.objects.get_or_create(name=role)
    return User.objects.create_user(
        phone=phone, password="pass",
        role=r, is_active=True, is_verified=True)


class TestNotificationList(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user   = setup_user()
        self.client.force_authenticate(user=self.user)

    def test_list_empty_initially(self):
        res = self.client.get("/api/v1/notifications/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data.get("count", 0), 0)

    def test_unread_count_zero_initially(self):
        res = self.client.get("/api/v1/notifications/unread-count/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["unread_count"], 0)

    def test_mark_all_read(self):
        from apps.notifications.models import Notification
        Notification.objects.create(
            user=self.user, type="general",
            title="Test", body="Test notif", is_read=False)
        res = self.client.post("/api/v1/notifications/mark-all-read/")
        self.assertEqual(res.status_code, 200)
        res2 = self.client.get("/api/v1/notifications/unread-count/")
        self.assertEqual(res2.data["unread_count"], 0)

    def test_register_push_token(self):
        res = self.client.post("/api/v1/notifications/push-token/", {
            "token":    "ExponentPushToken[xxx]",
            "platform": "android",
        })
        self.assertEqual(res.status_code, 200)

    def test_epidemic_alerts_list(self):
        from apps.notifications.models import EpidemicAlert
        EpidemicAlert.objects.create(
            disease="Choléra", region="Littoral",
            severity="warning", message="Alerte active.",
            is_active=True, created_by=self.user)
        res = self.client.get("/api/v1/notifications/epidemic-alerts/")
        self.assertEqual(res.status_code, 200)
        self.assertGreaterEqual(len(res.data), 1)
