"""
CamerDoc — Configuration pytest + fixtures globales.
Ce fichier est automatiquement chargé par pytest avant les tests.
"""
import os
import django
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.testing")


# ── Fixtures globales ─────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def django_db_setup():
    """Configuration de la base de données de test."""
    pass


@pytest.fixture
def api_client():
    """Client API DRF non authentifié."""
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def patient_role(db):
    from apps.users.models import Role
    role, _ = Role.objects.get_or_create(name="patient")
    return role


@pytest.fixture
def doctor_role(db):
    from apps.users.models import Role
    role, _ = Role.objects.get_or_create(name="doctor")
    return role


@pytest.fixture
def pharmacist_role(db):
    from apps.users.models import Role
    role, _ = Role.objects.get_or_create(name="pharmacist")
    return role


@pytest.fixture
def admin_role(db):
    from apps.users.models import Role
    role, _ = Role.objects.get_or_create(name="admin")
    return role


@pytest.fixture
def patient_user(db, patient_role):
    """Utilisateur patient de test."""
    from apps.users.models import User
    user = User.objects.create_user(
        phone="+237699900001",
        password="TestPass@2025",
        role=patient_role,
        is_active=True,
        is_verified=True,
    )
    return user


@pytest.fixture
def doctor_user(db, doctor_role):
    """Utilisateur médecin de test."""
    from apps.users.models import User
    from apps.doctors.models import DoctorProfile, Specialty
    user = User.objects.create_user(
        phone="+237699900002",
        password="TestPass@2025",
        role=doctor_role,
        is_active=True,
        is_verified=True,
    )
    specialty, _ = Specialty.objects.get_or_create(name="Médecine générale")
    DoctorProfile.objects.get_or_create(
        user=user,
        defaults={
            "first_name": "Test",
            "last_name": "Doctor",
            "license_number": "CM-MED-TEST-001",
            "specialty": specialty,
            "is_verified": True,
            "consultation_fee": 5000,
        }
    )
    return user


@pytest.fixture
def pharmacist_user(db, pharmacist_role):
    """Utilisateur pharmacien de test."""
    from apps.users.models import User
    from apps.pharmacists.models import PharmacistProfile
    user = User.objects.create_user(
        phone="+237699900003",
        password="TestPass@2025",
        role=pharmacist_role,
        is_active=True,
        is_verified=True,
    )
    PharmacistProfile.objects.get_or_create(
        user=user,
        defaults={
            "license_number": "CM-PHARM-TEST-001",
            "pharmacy_name": "Pharmacie Test",
            "city": "Yaoundé",
            "is_verified": True,
        }
    )
    return user


@pytest.fixture
def admin_user(db, admin_role):
    """Utilisateur administrateur de test."""
    from apps.users.models import User
    return User.objects.create_user(
        phone="+237699900004",
        password="TestPass@2025",
        role=admin_role,
        is_active=True,
        is_verified=True,
        is_staff=True,
    )


@pytest.fixture
def patient_profile(db, patient_user):
    """Profil patient complet."""
    from apps.patients.models import PatientProfile
    profile, _ = PatientProfile.objects.get_or_create(
        user=patient_user,
        defaults={
            "first_name": "Test",
            "last_name": "Patient",
            "city": "Yaoundé",
            "blood_type": "O+",
            "height_cm": 170,
            "weight_kg": 65,
        }
    )
    return profile


@pytest.fixture
def doctor_profile(db, doctor_user):
    """Profil médecin complet."""
    from apps.doctors.models import DoctorProfile
    return DoctorProfile.objects.get(user=doctor_user)


@pytest.fixture
def auth_patient_client(api_client, patient_user):
    """Client API authentifié en tant que patient."""
    api_client.force_authenticate(user=patient_user)
    return api_client


@pytest.fixture
def auth_doctor_client(api_client, doctor_user):
    """Client API authentifié en tant que médecin."""
    api_client.force_authenticate(user=doctor_user)
    return api_client


@pytest.fixture
def auth_admin_client(api_client, admin_user):
    """Client API authentifié en tant qu'admin."""
    api_client.force_authenticate(user=admin_user)
    return api_client


@pytest.fixture
def sample_medication(db):
    """Médicament de test."""
    from apps.prescriptions.models import Medication
    med, _ = Medication.objects.get_or_create(
        name_commercial="Coartem Test",
        defaults={
            "name_generic": "Artéméther/Luméfantrine",
            "category": "Antipaludéen",
            "requires_prescription": True,
        }
    )
    return med


@pytest.fixture
def sample_appointment(db, patient_profile, doctor_profile):
    """Rendez-vous de test."""
    from apps.consultations.models import Appointment
    from django.utils import timezone
    from datetime import timedelta
    return Appointment.objects.create(
        patient=patient_profile,
        doctor=doctor_profile,
        appointment_date=timezone.now().date() + timedelta(days=1),
        start_time="10:00:00",
        type="chat",
        status="confirmed",
        reason="Test consultation",
    )


@pytest.fixture
def sample_facility(db):
    """Établissement de santé de test."""
    from apps.facilities.models import HealthFacility
    facility, _ = HealthFacility.objects.get_or_create(
        name="Hôpital Test Fixture",
        defaults={
            "type": "hospital",
            "city": "Yaoundé",
            "region": "Centre",
            "latitude": 3.8667,
            "longitude": 11.5167,
            "has_emergency": True,
            "is_open_24h": True,
            "is_active": True,
        }
    )
    return facility
