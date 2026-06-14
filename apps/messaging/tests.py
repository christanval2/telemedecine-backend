"""Tests — Module Messaging."""
from django.test import TestCase
from rest_framework.test import APIClient


def setup_users():
    from apps.users.models import Role, User
    r, _ = Role.objects.get_or_create(name="patient")
    u1 = User.objects.create_user(
        phone="+237699011001", password="pass",
        role=r, is_active=True, is_verified=True)
    u2 = User.objects.create_user(
        phone="+237699011002", password="pass",
        role=r, is_active=True, is_verified=True)
    return u1, u2


class TestMessaging(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.u1, self.u2 = setup_users()
        self.client.force_authenticate(user=self.u1)

    def test_start_conversation(self):
        res = self.client.post("/api/v1/messages/start/", {"user_id": self.u2.id})
        self.assertEqual(res.status_code, 201)
        self.conv_id = res.data["id"]

    def test_start_twice_returns_existing(self):
        res1 = self.client.post("/api/v1/messages/start/", {"user_id": self.u2.id})
        res2 = self.client.post("/api/v1/messages/start/", {"user_id": self.u2.id})
        self.assertEqual(res1.data["id"], res2.data["id"])

    def test_send_message(self):
        res = self.client.post("/api/v1/messages/start/", {"user_id": self.u2.id})
        conv_id = res.data["id"]
        res2 = self.client.post(f"/api/v1/messages/{conv_id}/send/",
                                {"content": "Bonjour docteur !"})
        self.assertEqual(res2.status_code, 201)
        self.assertEqual(res2.data["content"], "Bonjour docteur !")

    def test_list_messages(self):
        res = self.client.post("/api/v1/messages/start/", {"user_id": self.u2.id})
        conv_id = res.data["id"]
        self.client.post(f"/api/v1/messages/{conv_id}/send/", {"content": "Hello"})
        res2 = self.client.get(f"/api/v1/messages/{conv_id}/messages/")
        self.assertEqual(res2.status_code, 200)
        self.assertGreaterEqual(len(res2.data), 1)

    def test_conversation_list(self):
        self.client.post("/api/v1/messages/start/", {"user_id": self.u2.id})
        res = self.client.get("/api/v1/messages/")
        self.assertEqual(res.status_code, 200)
