"""Tests — Module Consultations."""
from django.test import TestCase
from rest_framework.test import APIClient
from django.utils import timezone
from datetime import timedelta


def setup_patient():
    from apps.users.models import Role, User
    from apps.patients.models import PatientProfile
    r, _ = Role.objects.get_or_create(name="patient")
    u = User.objects.create_user(
        phone="+237699007001", password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PatientProfile.objects.get_or_create(user=u)
    return u, p


def setup_doctor():
    from apps.users.models import Role, User
    from apps.doctors.models import DoctorProfile, Specialty
    r, _ = Role.objects.get_or_create(name="doctor")
    u = User.objects.create_user(
        phone="+237699007002", password="pass",
        role=r, is_active=True, is_verified=True)
    s, _ = Specialty.objects.get_or_create(name="Médecine générale")
    d, _ = DoctorProfile.objects.get_or_create(
        user=u,
        defaults={
            "first_name": "Test", "last_name": "Doctor",
            "license_number": "CM-MED-2024-007",
            "specialty": s, "is_verified": True,
            "consultation_fee": 5000,
        })
    return u, d


class TestAppointments(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.patient_user, self.patient = setup_patient()
        self.doctor_user,  self.doctor  = setup_doctor()

    def test_patient_can_book_appointment(self):
        self.client.force_authenticate(user=self.patient_user)
        tomorrow = (timezone.now().date() + timedelta(days=1)).isoformat()
        res = self.client.post("/api/v1/consultations/appointments/create/", {
            "doctor":           self.doctor.id,
            "appointment_date": tomorrow,
            "start_time":       "09:00:00",
            "type":             "chat",
            "reason":           "Fièvre",
        })
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["status"], "pending")

    def test_doctor_cannot_book_appointment(self):
        self.client.force_authenticate(user=self.doctor_user)
        tomorrow = (timezone.now().date() + timedelta(days=1)).isoformat()
        res = self.client.post("/api/v1/consultations/appointments/create/", {
            "doctor":           self.doctor.id,
            "appointment_date": tomorrow,
            "start_time":       "09:00:00",
            "type":             "chat",
        })
        self.assertEqual(res.status_code, 403)

    def test_past_date_rejected(self):
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.post("/api/v1/consultations/appointments/create/", {
            "doctor":           self.doctor.id,
            "appointment_date": "2020-01-01",
            "start_time":       "09:00:00",
            "type":             "chat",
        })
        self.assertEqual(res.status_code, 400)

    def test_list_appointments(self):
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.get("/api/v1/consultations/appointments/")
        self.assertEqual(res.status_code, 200)

    def test_cancel_appointment(self):
        from apps.consultations.models import Appointment
        appt = Appointment.objects.create(
            patient=self.patient, doctor=self.doctor,
            appointment_date=timezone.now().date() + timedelta(days=2),
            start_time="10:00:00", type="chat", status="confirmed")
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.post(
            f"/api/v1/consultations/appointments/{appt.id}/cancel/",
            {"reason": "Indisponible"})
        self.assertEqual(res.status_code, 200)
        appt.refresh_from_db()
        self.assertEqual(appt.status, "cancelled")
