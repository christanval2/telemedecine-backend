import pytest
from rest_framework.test import APIClient
from django.utils import timezone
from datetime import timedelta
from apps.users.models import Role, User
from apps.patients.models import PatientProfile
from apps.doctors.models import DoctorProfile, Specialty
from apps.prescriptions.models import Medication


@pytest.mark.django_db
class DebugPrescription:
    def setup_method(self):
        self.client = APIClient()
        r, _ = Role.objects.get_or_create(name='patient')
        self.patient_user = User.objects.create_user(
            phone='+237699900301', password='pass', role=r,
            is_active=True, is_verified=True)
        self.patient, _ = PatientProfile.objects.get_or_create(
            user=self.patient_user,
            defaults={'first_name': 'Test', 'last_name': 'Patient'})

        r2, _ = Role.objects.get_or_create(name='doctor')
        self.doctor_user = User.objects.create_user(
            phone='+237699900302', password='pass', role=r2,
            is_active=True, is_verified=True)
        s, _ = Specialty.objects.get_or_create(name='Médecine générale')
        self.doctor, _ = DoctorProfile.objects.get_or_create(
            user=self.doctor_user,
            defaults={
                'first_name': 'Jean', 'last_name': 'MBOCK',
                'license_number': 'CM-MED-FLOW-301',
                'specialty': s, 'is_verified': True,
                'consultation_fee': 5000, 'city': 'Yaoundé',
            })
        self.tomorrow = (timezone.now().date() + timedelta(days=1)).isoformat()

    def test_debug(self):
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.post('/api/v1/consultations/appointments/create/', {
            'doctor': self.doctor.id,
            'appointment_date': self.tomorrow,
            'start_time': '09:00:00',
            'type': 'chat',
            'reason': 'Test',
        })
        print('\nAPPOINTMENT:', res.status_code, res.data)
        appt_id = res.data['id']

        self.client.force_authenticate(user=self.doctor_user)
        res = self.client.post('/api/v1/consultations/appointments/%s/start/' % appt_id)
        print('START:', res.status_code, res.data)
        consult_id = res.data['id']

        med, _ = Medication.objects.get_or_create(
            name_commercial='Coartem', defaults={'category': 'Antipaludéen'})
        data = {
            'consultation': consult_id,
            'patient': self.patient.id,
            'notes': 'Test',
            'valid_until': (timezone.now().date() + timedelta(days=30)).isoformat(),
            'items': [{
                'medication': med.id,
                'medication_name': 'Coartem',
                'dosage': '80mg',
                'frequency': '2x par jour',
                'duration_days': 3,
                'quantity': 6,
                'route': 'oral',
            }],
        }
        res = self.client.post('/api/v1/prescriptions/create/', data, format='json')
        print('PRESCRIPTION:', res.status_code, res.data)
        assert False
