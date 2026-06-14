"""Tests — Module Doctors."""
from django.test import TestCase
from rest_framework.test import APIClient


def setup_doctor():
    from apps.users.models import Role, User
    from apps.doctors.models import DoctorProfile, Specialty
    r, _ = Role.objects.get_or_create(name="doctor")
    u = User.objects.create_user(
        phone="+237699002001", password="pass",
        role=r, is_active=True, is_verified=True)
    s, _ = Specialty.objects.get_or_create(name="Médecine générale")
    d, _ = DoctorProfile.objects.get_or_create(
        user=u,
        defaults={
            "first_name": "Jean", "last_name": "MBOCK",
            "license_number": "CM-MED-2024-001",
            "specialty": s, "is_verified": True,
            "consultation_fee": 5000,
        })
    return u, d


class TestDoctorList(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_list_doctors_public(self):
        """La liste des médecins est accessible sans authentification."""
        setup_doctor()
        res = self.client.get("/api/v1/doctors/")
        self.assertEqual(res.status_code, 200)

    def test_list_returns_verified_only(self):
        from apps.users.models import Role, User
        from apps.doctors.models import DoctorProfile
        r, _ = Role.objects.get_or_create(name="doctor")
        u = User.objects.create_user(
            phone="+237699002002", password="pass",
            role=r, is_active=True)
        DoctorProfile.objects.create(
            user=u, license_number="CM-MED-2024-002",
            is_verified=False)
        res = self.client.get("/api/v1/doctors/")
        for d in res.data.get("results", []):
            self.assertTrue(d["is_verified"])

    def test_search_by_name(self):
        setup_doctor()
        res = self.client.get("/api/v1/doctors/?search=MBOCK")
        self.assertEqual(res.status_code, 200)

    def test_filter_by_city(self):
        u, d = setup_doctor()
        d.city = "Douala"
        d.save()
        res = self.client.get("/api/v1/doctors/?city=Douala")
        self.assertEqual(res.status_code, 200)


class TestDoctorProfile(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user, self.doctor = setup_doctor()
        self.client.force_authenticate(user=self.user)

    def test_get_my_profile(self):
        res = self.client.get("/api/v1/doctors/me/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("license_number", res.data)

    def test_toggle_availability(self):
        initial = self.doctor.is_available
        res = self.client.post("/api/v1/doctors/me/toggle-availability/")
        self.assertEqual(res.status_code, 200)
        self.doctor.refresh_from_db()
        self.assertNotEqual(self.doctor.is_available, initial)

    def test_add_availability(self):
        res = self.client.post("/api/v1/doctors/me/availabilities/", {
            "day_of_week": 0,
            "start_time":  "08:00:00",
            "end_time":    "17:00:00",
        })
        self.assertEqual(res.status_code, 201)
