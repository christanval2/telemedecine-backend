"""Tests — Module Medical Records."""
from django.test import TestCase
from rest_framework.test import APIClient


def setup_patient():
    from apps.users.models import Role, User
    from apps.patients.models import PatientProfile
    r, _ = Role.objects.get_or_create(name="patient")
    u = User.objects.create_user(
        phone="+237699010001", password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PatientProfile.objects.get_or_create(user=u)
    return u, p


class TestVitalSigns(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user, _ = setup_patient()
        self.client.force_authenticate(user=self.user)

    def test_create_vital_sign(self):
        res = self.client.post("/api/v1/medical-records/vital-signs/", {
            "systolic_bp":  120,
            "diastolic_bp": 80,
            "heart_rate":   72,
            "temperature":  36.8,
        })
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["bp_status"], "normal")

    def test_high_bp_detected(self):
        res = self.client.post("/api/v1/medical-records/vital-signs/", {
            "systolic_bp":  150,
            "diastolic_bp": 95,
        })
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["bp_status"], "high")

    def test_list_vital_signs(self):
        self.client.post("/api/v1/medical-records/vital-signs/", {"temperature": 37.0})
        res = self.client.get("/api/v1/medical-records/vital-signs/")
        self.assertEqual(res.status_code, 200)

    def test_create_vaccination(self):
        res = self.client.post("/api/v1/medical-records/vaccinations/", {
            "vaccine_name":    "BCG",
            "administered_at": "2023-01-15",
        })
        self.assertEqual(res.status_code, 201)


class TestVitalSignsUtils(TestCase):
    def test_get_vital_status_normal(self):
        from apps.medical_records.utils import get_vital_status
        self.assertEqual(get_vital_status("systolic_bp", 120), "normal")

    def test_get_vital_status_high(self):
        from apps.medical_records.utils import get_vital_status
        self.assertEqual(get_vital_status("systolic_bp", 150), "high")

    def test_calculate_bmi_normal(self):
        from apps.medical_records.utils import calculate_bmi
        result = calculate_bmi(70, 175)
        self.assertAlmostEqual(result["bmi"], 22.9, delta=0.1)
        self.assertIn("normal", result["category"].lower())

    def test_calculate_bmi_obese(self):
        from apps.medical_records.utils import calculate_bmi
        result = calculate_bmi(100, 160)
        self.assertIn("obésité", result["category"].lower())
