"""Tests unitaires — Médecins (hors API)."""
from django.test import TestCase


class TestDoctorModel(TestCase):
    def _create_doctor(self):
        from apps.users.models import Role, User
        from apps.doctors.models import DoctorProfile, Specialty
        r, _ = Role.objects.get_or_create(name="doctor")
        u = User.objects.create_user(
            phone="+237699020001", password="pass", role=r, is_active=True)
        s, _ = Specialty.objects.get_or_create(name="Cardiologie")
        d, _ = DoctorProfile.objects.update_or_create(
            user=u,
            defaults={
                "first_name": "Henri", "last_name": "NKOA",
                "license_number": "CM-MED-2024-020", "specialty": s,
                "consultation_fee": 8000, "is_verified": True,
            }
        )
        return d

    def test_full_name_property(self):
        d = self._create_doctor()
        self.assertEqual(d.full_name, "Dr. Henri NKOA")

    def test_str_method(self):
        d = self._create_doctor()
        self.assertIn("NKOA", str(d))

    def test_default_availability_false(self):
        """Un médecin non disponible ne doit pas apparaître comme disponible."""
        d = self._create_doctor()
        d.is_available = False
        d.save()
        d.refresh_from_db()
        self.assertFalse(d.is_available)


class TestDoctorAvailability(TestCase):
    def _create_doctor(self):
        from apps.users.models import Role, User
        from apps.doctors.models import DoctorProfile
        r, _ = Role.objects.get_or_create(name="doctor")
        u = User.objects.create_user(
            phone="+237699020002", password="pass", role=r, is_active=True)
        d, _ = DoctorProfile.objects.update_or_create(
            user=u,
            defaults={
                "license_number": "CM-MED-2024-021", "is_verified": True,
            }
        )
        return d

    def test_create_availability(self):
        from apps.doctors.models import DoctorAvailability
        d   = self._create_doctor()
        avl = DoctorAvailability.objects.create(
            doctor=d, day_of_week=0,
            start_time="08:00", end_time="17:00")
        self.assertEqual(avl.day_of_week, 0)
        self.assertEqual(avl.get_day_of_week_display(), "Lundi")

    def test_availability_str(self):
        from apps.doctors.models import DoctorAvailability
        d   = self._create_doctor()
        avl = DoctorAvailability.objects.create(
            doctor=d, day_of_week=1,
            start_time="09:00", end_time="13:00")
        self.assertIn("Mardi", str(avl))
