"""Tests — Module Prescriptions."""
from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch


def setup_patient():
    from apps.users.models import Role, User
    from apps.patients.models import PatientProfile
    r, _ = Role.objects.get_or_create(name="patient")
    u = User.objects.create_user(
        phone="+237699003001", password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PatientProfile.objects.get_or_create(user=u)
    return u, p


def setup_doctor():
    from apps.users.models import Role, User
    from apps.doctors.models import DoctorProfile, Specialty
    r, _ = Role.objects.get_or_create(name="doctor")
    u = User.objects.create_user(
        phone="+237699003002", password="pass",
        role=r, is_active=True, is_verified=True)
    s, _ = Specialty.objects.get_or_create(name="Médecine générale")
    d, _ = DoctorProfile.objects.get_or_create(
        user=u,
        defaults={
            "first_name": "Alice", "last_name": "FOUDA",
            "license_number": "CM-MED-2024-003",
            "specialty": s, "is_verified": True,
        })
    return u, d


class TestMedicationList(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_medication_list_accessible(self):
        from apps.prescriptions.models import Medication
        Medication.objects.create(
            name_commercial="Coartem",
            category="Antipaludéen",
        )
        res = self.client.get("/api/v1/prescriptions/medications/")
        self.assertIn(res.status_code, [200, 401])


class TestMedicationReminders(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user, self.patient = setup_patient()
        self.client.force_authenticate(user=self.user)

    def test_create_reminder(self):
        from django.utils import timezone
        res = self.client.post("/api/v1/prescriptions/reminders/", {
            "medication_name": "Coartem",
            "reminder_time":   "08:00:00",
            "days_of_week":    [0, 1, 2, 3, 4],
            "start_date":      timezone.now().date().isoformat(),
        })
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["medication_name"], "Coartem")

    def test_list_reminders(self):
        res = self.client.get("/api/v1/prescriptions/reminders/")
        self.assertEqual(res.status_code, 200)

    def test_deactivate_reminder(self):
        from apps.prescriptions.models import MedicationReminder
        from django.utils import timezone
        r = MedicationReminder.objects.create(
            patient=self.patient,
            medication_name="Paracétamol",
            reminder_time="12:00:00",
            days_of_week=[0,1,2,3,4,5,6],
            start_date=timezone.now().date(),
            is_active=True,
        )
        res = self.client.patch(f"/api/v1/prescriptions/reminders/{r.id}/",
                                {"is_active": False})
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.data["is_active"])


class TestGeneratePrescriptionNumber(TestCase):
    def test_format(self):
        from apps.prescriptions.utils import generate_prescription_number
        num = generate_prescription_number()
        self.assertTrue(num.startswith("RX-"))
        self.assertGreater(len(num), 10)

    def test_unique(self):
        from apps.prescriptions.utils import generate_prescription_number
        nums = {generate_prescription_number() for _ in range(100)}
        self.assertEqual(len(nums), 100)
