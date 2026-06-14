"""Tests unitaires — Prescriptions (hors API)."""
from django.test import TestCase


class TestMedicationModel(TestCase):
    def test_create_medication(self):
        from apps.prescriptions.models import Medication
        med = Medication.objects.create(
            name_commercial="Paracétamol Test",
            name_generic="Acétaminophène",
            category="Analgésique",
            requires_prescription=False,
        )
        self.assertEqual(str(med), "Paracétamol Test")

    def test_requires_prescription_default_true(self):
        from apps.prescriptions.models import Medication
        med = Medication.objects.create(name_commercial="Med sans genre")
        self.assertTrue(med.requires_prescription)


class TestPrescriptionUtils(TestCase):
    def test_prescription_number_format(self):
        from apps.prescriptions.utils import generate_prescription_number
        num = generate_prescription_number()
        parts = num.split("-")
        self.assertEqual(parts[0], "RX")
        self.assertEqual(len(parts), 3)

    def test_prescription_numbers_unique(self):
        from apps.prescriptions.utils import generate_prescription_number
        numbers = {generate_prescription_number() for _ in range(50)}
        self.assertEqual(len(numbers), 50)


class TestMedicationReminderModel(TestCase):
    def _setup(self):
        from apps.users.models import Role, User
        from apps.patients.models import PatientProfile
        r, _ = Role.objects.get_or_create(name="patient")
        u = User.objects.create_user(
            phone="+237699022001", password="pass", role=r, is_active=True)
        p, _ = PatientProfile.objects.get_or_create(user=u)
        return p

    def test_create_reminder(self):
        from apps.prescriptions.models import MedicationReminder
        from django.utils import timezone
        p = self._setup()
        r = MedicationReminder.objects.create(
            patient=p,
            medication_name="Coartem",
            reminder_time="08:00:00",
            days_of_week=[0, 1, 2, 3, 4],
            start_date=timezone.now().date(),
            is_active=True,
        )
        self.assertEqual(r.medication_name, "Coartem")
        self.assertTrue(r.is_active)
        self.assertIn(0, r.days_of_week)
