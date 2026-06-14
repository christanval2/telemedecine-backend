"""Tests unitaires — Patients (hors API)."""
from django.test import TestCase


class TestPatientModel(TestCase):
    def _create_patient(self, phone="+237699021001"):
        from apps.users.models import Role, User
        from apps.patients.models import PatientProfile
        r, _ = Role.objects.get_or_create(name="patient")
        u = User.objects.create_user(
            phone=phone, password="pass", role=r, is_active=True)
        p, _ = PatientProfile.objects.update_or_create(
            user=u,
            defaults={
                "first_name": "Marie", "last_name": "BIKO",
                "height_cm": 165, "weight_kg": 60, "blood_type": "A+",
            }
        )
        return p

    def test_full_name(self):
        p = self._create_patient()
        self.assertEqual(p.full_name, "Marie BIKO")

    def test_bmi_calculation(self):
        p = self._create_patient()
        bmi = p.bmi
        self.assertIsNotNone(bmi)
        self.assertAlmostEqual(bmi, 22.0, delta=0.5)

    def test_bmi_none_without_measurements(self):
        from apps.users.models import Role, User
        from apps.patients.models import PatientProfile
        r, _ = Role.objects.get_or_create(name="patient")
        u = User.objects.create_user(
            phone="+237699021002", password="pass", role=r)
        p, _ = PatientProfile.objects.update_or_create(user=u)
        self.assertIsNone(p.bmi)

    def test_allergy_creation(self):
        from apps.patients.models import PatientAllergy
        p = self._create_patient("+237699021003")
        a = PatientAllergy.objects.create(
            patient=p, allergen="Pénicilline",
            severity="severe", reaction="Choc anaphylactique")
        self.assertEqual(str(a), f"{p} — Pénicilline")


class TestChronicDisease(TestCase):
    def test_create_chronic_disease(self):
        from apps.users.models import Role, User
        from apps.patients.models import PatientProfile, PatientChronicDisease
        r, _ = Role.objects.get_or_create(name="patient")
        u = User.objects.create_user(
            phone="+237699021004", password="pass", role=r)
        p, _ = PatientProfile.objects.get_or_create(user=u)
        cd = PatientChronicDisease.objects.create(
            patient=p, disease_name="Diabète de type 2",
            diagnosed_at="2020-03-15")
        self.assertEqual(cd.disease_name, "Diabète de type 2")
