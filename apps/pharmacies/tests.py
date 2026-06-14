"""Tests — Module Pharmacies."""
from django.test import TestCase
from rest_framework.test import APIClient


def setup_pharmacist():
    from apps.users.models import Role, User
    from apps.pharmacists.models import PharmacistProfile
    r, _ = Role.objects.get_or_create(name="pharmacist")
    u = User.objects.create_user(
        phone="+237699012001", password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PharmacistProfile.objects.get_or_create(
        user=u,
        defaults={"license_number": "CM-PHARM-2024-001",
                  "pharmacy_name": "Pharmacie Test",
                  "city": "Yaoundé", "is_verified": True})
    return u, p


def setup_patient():
    from apps.users.models import Role, User
    from apps.patients.models import PatientProfile
    r, _ = Role.objects.get_or_create(name="patient")
    u = User.objects.create_user(
        phone="+237699012002", password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PatientProfile.objects.get_or_create(user=u)
    return u, p


class TestDrugStock(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.pharm_user, self.pharm = setup_pharmacist()
        self.client.force_authenticate(user=self.pharm_user)

    def test_add_stock(self):
        from apps.prescriptions.models import Medication
        med = Medication.objects.create(name_commercial="Coartem Test")
        res = self.client.post("/api/v1/pharmacies/stock/me/", {
            "medication":  med.id,
            "quantity":    100,
            "price":       2500,
            "is_available": True,
        })
        self.assertEqual(res.status_code, 201)

    def test_list_my_stock(self):
        res = self.client.get("/api/v1/pharmacies/stock/me/")
        self.assertEqual(res.status_code, 200)

    def test_low_stock_alert_endpoint(self):
        res = self.client.get("/api/v1/pharmacies/stock/low-alert/")
        self.assertEqual(res.status_code, 200)


class TestDrugOrders(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.patient_user, self.patient = setup_patient()
        _, self.pharm = setup_pharmacist()
        self.client.force_authenticate(user=self.patient_user)

    def test_patient_can_view_orders(self):
        res = self.client.get("/api/v1/pharmacies/orders/")
        self.assertEqual(res.status_code, 200)
