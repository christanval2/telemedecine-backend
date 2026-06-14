"""Tests — Module Pharmacists."""
from django.test import TestCase
from rest_framework.test import APIClient


def setup_pharmacist():
    from apps.users.models import Role, User
    from apps.pharmacists.models import PharmacistProfile
    r, _ = Role.objects.get_or_create(name="pharmacist")
    u = User.objects.create_user(
        phone="+237699013001", password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PharmacistProfile.objects.get_or_create(
        user=u,
        defaults={"license_number": "CM-PHARM-2024-013",
                  "pharmacy_name": "Pharmacie Centrale",
                  "city": "Douala", "is_verified": True})
    return u, p


class TestPharmacistProfile(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user, self.pharm = setup_pharmacist()
        self.client.force_authenticate(user=self.user)

    def test_get_my_profile(self):
        res = self.client.get("/api/v1/pharmacists/me/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("pharmacy_name", res.data)

    def test_update_profile(self):
        res = self.client.patch("/api/v1/pharmacists/me/", {
            "pharmacy_name": "Grande Pharmacie Centrale",
            "has_delivery":  True,
        })
        self.assertEqual(res.status_code, 200)

    def test_pharmacist_list_public(self):
        self.client.force_authenticate(user=None)
        res = self.client.get("/api/v1/pharmacists/")
        self.assertEqual(res.status_code, 200)
