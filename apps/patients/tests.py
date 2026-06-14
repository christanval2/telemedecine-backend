"""Tests — Module Patients."""
from django.test import TestCase
from rest_framework.test import APIClient


def setup_patient():
    from apps.users.models import Role, User
    from apps.patients.models import PatientProfile
    r, _ = Role.objects.get_or_create(name="patient")
    u = User.objects.create_user(
        phone="+237699001001", password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PatientProfile.objects.get_or_create(user=u)
    return u, p


class TestPatientProfile(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user, self.profile = setup_patient()
        self.client.force_authenticate(user=self.user)

    def test_get_my_profile(self):
        res = self.client.get("/api/v1/patients/me/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("blood_type", res.data)

    def test_update_profile(self):
        res = self.client.patch("/api/v1/patients/me/", {
            "first_name": "Paul",
            "last_name":  "KAMGA",
            "city":       "Yaoundé",
            "blood_type": "O+",
        })
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["first_name"], "Paul")
        self.assertEqual(res.data["blood_type"], "O+")

    def test_bmi_calculated(self):
        self.client.patch("/api/v1/patients/me/", {
            "height_cm": 175,
            "weight_kg": 70,
        })
        res = self.client.get("/api/v1/patients/me/")
        self.assertIsNotNone(res.data["bmi"])

    def test_add_allergy(self):
        res = self.client.post("/api/v1/patients/me/allergies/", {
            "allergen": "Pénicilline",
            "severity": "severe",
            "reaction": "Choc anaphylactique",
        })
        self.assertEqual(res.status_code, 201)

    def test_list_allergies(self):
        from apps.patients.models import PatientAllergy
        PatientAllergy.objects.create(
            patient=self.profile, allergen="Aspirine",
            severity="mild", reaction="Rash")
        res = self.client.get("/api/v1/patients/me/allergies/")
        self.assertEqual(res.status_code, 200)
        self.assertGreaterEqual(len(res.data), 1)

    def test_unauthenticated_cannot_access(self):
        self.client.force_authenticate(user=None)
        res = self.client.get("/api/v1/patients/me/")
        self.assertEqual(res.status_code, 401)
