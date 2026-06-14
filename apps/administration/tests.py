"""Tests — Module Administration."""
from django.test import TestCase
from rest_framework.test import APIClient


def setup_admin():
    from apps.users.models import Role, User
    r, _ = Role.objects.get_or_create(name="admin")
    u = User.objects.create_user(
        phone="+237699006001", password="pass",
        role=r, is_active=True, is_verified=True, is_staff=True)
    return u


def setup_patient():
    from apps.users.models import Role, User
    r, _ = Role.objects.get_or_create(name="patient")
    return User.objects.create_user(
        phone="+237699006002", password="pass",
        role=r, is_active=True, is_verified=True)


class TestDashboard(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin  = setup_admin()
        self.client.force_authenticate(user=self.admin)

    def test_dashboard_accessible_by_admin(self):
        res = self.client.get("/api/v1/admin/dashboard/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("total_patients",      res.data)
        self.assertIn("total_doctors",       res.data)
        self.assertIn("total_consultations", res.data)
        self.assertIn("revenue_total_xaf",   res.data)

    def test_dashboard_denied_for_patient(self):
        patient = setup_patient()
        self.client.force_authenticate(user=patient)
        res = self.client.get("/api/v1/admin/dashboard/")
        self.assertEqual(res.status_code, 403)


class TestUserManagement(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin  = setup_admin()
        self.client.force_authenticate(user=self.admin)

    def test_list_all_users(self):
        setup_patient()
        res = self.client.get("/api/v1/admin/users/")
        self.assertEqual(res.status_code, 200)
        self.assertGreaterEqual(len(res.data.get("results", [])), 1)

    def test_toggle_block_user(self):
        patient = setup_patient()
        res = self.client.post(f"/api/v1/admin/users/{patient.id}/toggle-block/")
        self.assertEqual(res.status_code, 200)
        patient.refresh_from_db()
        self.assertTrue(patient.is_blocked)

    def test_cannot_block_self(self):
        res = self.client.post(f"/api/v1/admin/users/{self.admin.id}/toggle-block/")
        self.assertEqual(res.status_code, 400)


class TestAppSettings(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin  = setup_admin()
        self.client.force_authenticate(user=self.admin)

    def test_create_setting(self):
        res = self.client.post("/api/v1/admin/settings/", {
            "key":         "test_setting",
            "value":       "test_value",
            "description": "Paramètre de test",
        })
        self.assertEqual(res.status_code, 201)

    def test_list_settings(self):
        res = self.client.get("/api/v1/admin/settings/")
        self.assertEqual(res.status_code, 200)
