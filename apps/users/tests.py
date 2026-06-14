"""Tests complets — Module Users."""
from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch


def make_role(name):
    from apps.users.models import Role
    r, _ = Role.objects.get_or_create(name=name)
    return r


def make_user(phone="+237699000099", role="patient", active=True, verified=True):
    from apps.users.models import User
    r = make_role(role)
    u = User.objects.create_user(phone=phone, password="pass1234",
                                  role=r, is_active=active, is_verified=verified)
    return u


class TestUserModel(TestCase):
    def test_is_patient_property(self):
        u = make_user(role="patient")
        self.assertTrue(u.is_patient)
        self.assertFalse(u.is_doctor)

    def test_is_doctor_property(self):
        u = make_user(phone="+237699000001", role="doctor")
        self.assertTrue(u.is_doctor)

    def test_str_returns_phone(self):
        u = make_user()
        self.assertIn("699000099", str(u))

    def test_create_superuser(self):
        from apps.users.models import User
        make_role("admin")
        su = User.objects.create_superuser(phone="+237699000098", password="admin123")
        self.assertTrue(su.is_staff)
        self.assertTrue(su.is_superuser)


class TestOTPModel(TestCase):
    def test_otp_is_valid(self):
        from apps.users.models import OTPCode
        from django.utils import timezone
        from datetime import timedelta
        u   = make_user()
        otp = OTPCode.objects.create(
            user=u, code="123456", type=OTPCode.REGISTRATION,
            expires_at=timezone.now() + timedelta(minutes=10))
        self.assertTrue(otp.is_valid())

    def test_otp_expired(self):
        from apps.users.models import OTPCode
        from django.utils import timezone
        from datetime import timedelta
        u   = make_user(phone="+237699000097")
        otp = OTPCode.objects.create(
            user=u, code="999999", type=OTPCode.LOGIN,
            expires_at=timezone.now() - timedelta(minutes=1))
        self.assertFalse(otp.is_valid())

    def test_otp_used(self):
        from apps.users.models import OTPCode
        from django.utils import timezone
        from datetime import timedelta
        u   = make_user(phone="+237699000096")
        otp = OTPCode.objects.create(
            user=u, code="111111", type=OTPCode.REGISTRATION,
            is_used=True,
            expires_at=timezone.now() + timedelta(minutes=10))
        self.assertFalse(otp.is_valid())


class TestAuthEndpoints(TestCase):
    def setUp(self):
        self.client = APIClient()
        make_role("patient")
        make_role("doctor")

    @patch("apps.users.views.send_otp_sms")
    @patch("apps.users.views.generate_otp", return_value="123456")
    def test_register_success(self, mock_otp, mock_sms):
        res = self.client.post("/api/v1/auth/register/", {
            "phone":     "+237699000088",
            "password":  "Test@12345",
            "role_name": "patient",
        })
        self.assertEqual(res.status_code, 201)
        self.assertIn("user_id", res.data)
        mock_sms.assert_called_once()

    def test_register_missing_fields(self):
        res = self.client.post("/api/v1/auth/register/", {"phone": "+237699000087"})
        self.assertEqual(res.status_code, 400)

    def test_login_inactive_user(self):
        make_user(phone="+237699000086", active=False, verified=False)
        res = self.client.post("/api/v1/auth/login/", {
            "phone":    "+237699000086",
            "password": "pass1234",
        })
        self.assertEqual(res.status_code, 400)

    def test_me_requires_auth(self):
        res = self.client.get("/api/v1/auth/me/")
        self.assertEqual(res.status_code, 401)

    def test_me_returns_user_data(self):
        u = make_user(phone="+237699000085")
        self.client.force_authenticate(user=u)
        res = self.client.get("/api/v1/auth/me/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["phone"], "+237699000085")
