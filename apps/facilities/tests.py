"""Tests — Module Facilities."""
from django.test import TestCase
from rest_framework.test import APIClient


class TestFacilityList(TestCase):
    def setUp(self):
        self.client = APIClient()
        from apps.facilities.models import HealthFacility
        HealthFacility.objects.create(
            name="Hôpital Test", type="hospital",
            city="Yaoundé", region="Centre",
            latitude=3.8667, longitude=11.5167,
            has_emergency=True, is_active=True)

    def test_list_public(self):
        res = self.client.get("/api/v1/facilities/")
        self.assertEqual(res.status_code, 200)

    def test_filter_by_city(self):
        res = self.client.get("/api/v1/facilities/?city=Yaoundé")
        self.assertEqual(res.status_code, 200)
        for f in res.data.get("results", res.data):
            self.assertIn("yaoundé", f["city"].lower())

    def test_filter_by_type(self):
        res = self.client.get("/api/v1/facilities/?type=hospital")
        self.assertEqual(res.status_code, 200)

    def test_nearby_endpoint(self):
        res = self.client.get("/api/v1/facilities/nearby/?lat=3.866&lng=11.516&radius=5")
        self.assertEqual(res.status_code, 200)

    def test_detail_view(self):
        from apps.facilities.models import HealthFacility
        f = HealthFacility.objects.first()
        res = self.client.get(f"/api/v1/facilities/{f.id}/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["name"], f.name)
