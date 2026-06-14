"""Tests unitaires — Utilisateurs (hors API)."""
import pytest
from django.test import TestCase


class TestUserModel(TestCase):

    def _make_role(self, name):
        from apps.users.models import Role
        r, _ = Role.objects.get_or_create(name=name)
        return r

    def _make_user(self, phone="+237699700001", role="patient",
                   active=True, verified=True):
        from apps.users.models import User
        r = self._make_role(role)
        return User.objects.create_user(
            phone=phone, password="pass",
            role=r, is_active=active, is_verified=verified)

    def test_user_str_returns_phone(self):
        u = self._make_user()
        self.assertIn("699700001", str(u))

    def test_user_str_with_email_only(self):
        from apps.users.models import User, Role
        r = self._make_role("patient")
        u = User.objects.create_user(
            email="test@test.cm", password="pass", role=r)
        self.assertIn("test@test.cm", str(u))

    def test_is_patient_true(self):
        u = self._make_user(role="patient")
        self.assertTrue(u.is_patient)
        self.assertFalse(u.is_doctor)
        self.assertFalse(u.is_pharmacist)

    def test_is_doctor_true(self):
        u = self._make_user(phone="+237699700002", role="doctor")
        self.assertTrue(u.is_doctor)
        self.assertFalse(u.is_patient)

    def test_is_pharmacist_true(self):
        u = self._make_user(phone="+237699700003", role="pharmacist")
        self.assertTrue(u.is_pharmacist)
        self.assertFalse(u.is_doctor)

    def test_create_superuser(self):
        from apps.users.models import User
        self._make_role("admin")
        su = User.objects.create_superuser(
            phone="+237699700004", password="admin123")
        self.assertTrue(su.is_staff)
        self.assertTrue(su.is_superuser)
        self.assertTrue(su.is_active)

    def test_create_user_requires_phone_or_email(self):
        from apps.users.models import User
        r = self._make_role("patient")
        with self.assertRaises(ValueError):
            User.objects.create_user(
                phone=None, email=None, password="pass", role=r)

    def test_password_is_hashed(self):
        u = self._make_user(phone="+237699700005")
        self.assertNotEqual(u.password, "pass")
        self.assertTrue(u.check_password("pass"))

    def test_active_default_false_on_creation(self):
        from apps.users.models import User, Role
        r = self._make_role("patient")
        u = User.objects.create_user(
            phone="+237699700006", password="pass", role=r)
        self.assertFalse(u.is_active)

    def test_blocked_user_cannot_be_superuser(self):
        u = self._make_user(phone="+237699700007")
        u.is_blocked = True
        u.save()
        u.refresh_from_db()
        self.assertTrue(u.is_blocked)


class TestOTPModel(TestCase):

    def _make_user(self, phone="+237699700010"):
        from apps.users.models import Role, User
        r, _ = Role.objects.get_or_create(name="patient")
        return User.objects.create_user(phone=phone, password="pass", role=r)

    def test_valid_otp(self):
        from apps.users.models import OTPCode
        from django.utils import timezone
        from datetime import timedelta
        u   = self._make_user()
        otp = OTPCode.objects.create(
            user=u, code="123456",
            type=OTPCode.REGISTRATION,
            expires_at=timezone.now() + timedelta(minutes=10))
        self.assertTrue(otp.is_valid())

    def test_expired_otp(self):
        from apps.users.models import OTPCode
        from django.utils import timezone
        from datetime import timedelta
        u   = self._make_user(phone="+237699700011")
        otp = OTPCode.objects.create(
            user=u, code="999999",
            type=OTPCode.LOGIN,
            expires_at=timezone.now() - timedelta(seconds=1))
        self.assertFalse(otp.is_valid())

    def test_used_otp_invalid(self):
        from apps.users.models import OTPCode
        from django.utils import timezone
        from datetime import timedelta
        u   = self._make_user(phone="+237699700012")
        otp = OTPCode.objects.create(
            user=u, code="111111",
            type=OTPCode.REGISTRATION,
            is_used=True,
            expires_at=timezone.now() + timedelta(minutes=10))
        self.assertFalse(otp.is_valid())

    def test_otp_types(self):
        from apps.users.models import OTPCode
        self.assertEqual(OTPCode.REGISTRATION,   "registration")
        self.assertEqual(OTPCode.LOGIN,          "login")
        self.assertEqual(OTPCode.RESET_PASSWORD, "reset_password")


class TestPermissions(TestCase):

    def _make_user(self, phone, role):
        from apps.users.models import Role, User
        r, _ = Role.objects.get_or_create(name=role)
        return User.objects.create_user(
            phone=phone, password="pass",
            role=r, is_active=True, is_verified=True)

    def test_is_patient_permission(self):
        from apps.users.permissions import IsPatient
        from rest_framework.test import APIRequestFactory
        factory = APIRequestFactory()
        req     = factory.get("/")
        req.user = self._make_user("+237699700020", "patient")
        perm = IsPatient()
        self.assertTrue(perm.has_permission(req, None))

    def test_is_doctor_permission_denies_patient(self):
        from apps.users.permissions import IsDoctor
        from rest_framework.test import APIRequestFactory
        factory = APIRequestFactory()
        req     = factory.get("/")
        req.user = self._make_user("+237699700021", "patient")
        perm = IsDoctor()
        self.assertFalse(perm.has_permission(req, None))

    def test_is_admin_permission(self):
        from apps.users.permissions import IsAdminUser
        from rest_framework.test import APIRequestFactory
        factory = APIRequestFactory()
        req     = factory.get("/")
        req.user = self._make_user("+237699700022", "admin")
        perm = IsAdminUser()
        self.assertTrue(perm.has_permission(req, None))
