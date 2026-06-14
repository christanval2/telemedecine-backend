"""Tests — Module Consultations"""
from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch


def create_patient_user():
    from apps.users.models import Role, User
    role, _ = Role.objects.get_or_create(name=Role.PATIENT)
    user = User.objects.create_user(
        phone="+237699111001", password="pass",
        role=role, is_active=True, is_verified=True)
    from apps.patients.models import PatientProfile
    PatientProfile.objects.get_or_create(user=user)
    return user


def create_doctor_user():
    from apps.users.models import Role, User
    from apps.doctors.models import DoctorProfile, Specialty
    role, _ = Role.objects.get_or_create(name=Role.DOCTOR)
    user = User.objects.create_user(
        phone="+237699111002", password="pass",
        role=role, is_active=True, is_verified=True)
    spec, _ = Specialty.objects.get_or_create(name="Médecine générale")
    DoctorProfile.objects.get_or_create(
        user=user,
        defaults={"first_name": "Test","last_name": "Doc",
                  "license_number": "TST-001","is_verified": True,
                  "specialty": spec, "consultation_fee": 5000}
    )
    return user


class TestAppointmentCreation(TestCase):
    def setUp(self):
        self.client  = APIClient()
        self.patient = create_patient_user()
        self.doctor  = create_doctor_user()

    def test_create_appointment_as_patient(self):
        from apps.doctors.models import DoctorProfile
        from django.utils import timezone
        doctor  = DoctorProfile.objects.get(user=self.doctor)
        tomorrow = (timezone.now().date() + timezone.timedelta(days=1)).isoformat()
        self.client.force_authenticate(user=self.patient)
        data = {
            "doctor":           doctor.id,
            "appointment_date": tomorrow,
            "start_time":       "09:00",
            "type":             "chat",
            "reason":           "Fièvre persistante",
        }
        res = self.client.post("/api/v1/consultations/appointments/create/", data)
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["status"], "pending")

    def test_create_appointment_past_date(self):
        from apps.doctors.models import DoctorProfile
        doctor = DoctorProfile.objects.get(user=self.doctor)
        self.client.force_authenticate(user=self.patient)
        data = {
            "doctor":           doctor.id,
            "appointment_date": "2020-01-01",
            "start_time":       "09:00",
            "type":             "chat",
        }
        res = self.client.post("/api/v1/consultations/appointments/create/", data)
        self.assertEqual(res.status_code, 400)

    def test_doctor_cannot_create_appointment(self):
        from apps.doctors.models import DoctorProfile
        doctor = DoctorProfile.objects.get(user=self.doctor)
        self.client.force_authenticate(user=self.doctor)
        from django.utils import timezone
        tomorrow = (timezone.now().date() + timezone.timedelta(days=1)).isoformat()
        data = {
            "doctor":           doctor.id,
            "appointment_date": tomorrow,
            "start_time":       "09:00",
            "type":             "chat",
        }
        res = self.client.post("/api/v1/consultations/appointments/create/", data)
        self.assertEqual(res.status_code, 403)
