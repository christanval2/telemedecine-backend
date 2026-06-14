"""
Tests d'intégration — Flux d'authentification complet
Couvre : inscription → OTP → connexion → profil → déconnexion
"""
import pytest
from rest_framework.test import APIClient
from unittest.mock import patch


@pytest.mark.django_db
class TestFullRegistrationFlow:
    """Flux complet d'inscription patient."""

    def setup_method(self):
        self.client = APIClient()
        from apps.users.models import Role
        Role.objects.get_or_create(name="patient")
        Role.objects.get_or_create(name="doctor")

    @patch("apps.users.views.send_otp_sms")
    @patch("apps.users.views.generate_otp", return_value="123456")
    def test_patient_full_registration(self, mock_otp, mock_sms):
        """Inscription → OTP → Connexion → Profil → Déconnexion."""

        # ── 1. Inscription ──────────────────────────────────────────────────
        res = self.client.post("/api/v1/auth/register/", {
            "phone":     "+237699800001",
            "password":  "Test@2025!",
            "role_name": "patient",
        })
        assert res.status_code == 201
        assert "user_id" in res.data
        user_id = res.data["user_id"]
        mock_sms.assert_called_once()

        # ── 2. Vérification OTP ─────────────────────────────────────────────
        res = self.client.post("/api/v1/auth/verify-otp/", {
            "user_id": user_id,
            "code":    "123456",
        })
        assert res.status_code == 200
        assert "access"  in res.data
        assert "refresh" in res.data
        access_token  = res.data["access"]
        refresh_token = res.data["refresh"]

        # ── 3. Accès au profil avec le token ────────────────────────────────
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")
        res = self.client.get("/api/v1/auth/me/")
        assert res.status_code == 200
        assert res.data["phone"] == "+237699800001"
        assert res.data["role"]["name"] == "patient"

        # ── 4. Mise à jour du profil patient ────────────────────────────────
        res = self.client.patch("/api/v1/patients/me/", {
            "first_name": "Test",
            "last_name":  "Patient",
            "city":       "Yaoundé",
            "blood_type": "O+",
        })
        assert res.status_code == 200
        assert res.data["first_name"] == "Test"
        assert res.data["blood_type"] == "O+"

        # ── 5. Ajout d'une allergie ─────────────────────────────────────────
        res = self.client.post("/api/v1/patients/me/allergies/", {
            "allergen": "Pénicilline",
            "severity": "severe",
            "reaction": "Choc anaphylactique",
        })
        assert res.status_code == 201

        # ── 6. Rafraîchissement du token ────────────────────────────────────
        self.client.credentials()
        res = self.client.post("/api/v1/auth/token/refresh/", {
            "refresh": refresh_token,
        })
        assert res.status_code == 200
        assert "access" in res.data

        # ── 7. Déconnexion ──────────────────────────────────────────────────
        new_access = res.data["access"]
        new_refresh = res.data["refresh"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {new_access}")
        res = self.client.post("/api/v1/auth/logout/", {
            "refresh": new_refresh,
        })
        assert res.status_code == 200

    @patch("apps.users.views.send_otp_sms")
    @patch("apps.users.views.generate_otp", return_value="654321")
    def test_doctor_full_registration(self, mock_otp, mock_sms):
        """Inscription médecin → vérification → profil médecin."""

        res = self.client.post("/api/v1/auth/register/", {
            "phone":     "+237699800002",
            "password":  "Doctor@2025!",
            "role_name": "doctor",
        })
        assert res.status_code == 201
        user_id = res.data["user_id"]

        res = self.client.post("/api/v1/auth/verify-otp/", {
            "user_id": user_id, "code": "654321",
        })
        assert res.status_code == 200
        access = res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        # Profil médecin créé automatiquement via signal
        res = self.client.get("/api/v1/doctors/me/")
        assert res.status_code == 200

    def test_login_with_wrong_password_fails(self):
        from apps.users.models import Role, User
        r, _ = Role.objects.get_or_create(name="patient")
        User.objects.create_user(
            phone="+237699800003", password="correct_pass",
            role=r, is_active=True, is_verified=True)

        res = self.client.post("/api/v1/auth/login/", {
            "phone":    "+237699800003",
            "password": "wrong_password",
        })
        assert res.status_code == 400

    def test_otp_wrong_code_fails(self):
        from apps.users.models import Role, User, OTPCode
        from django.utils import timezone
        from datetime import timedelta
        r, _ = Role.objects.get_or_create(name="patient")
        u = User.objects.create_user(
            phone="+237699800004", password="pass", role=r)
        OTPCode.objects.create(
            user=u, code="999999", type=OTPCode.REGISTRATION,
            expires_at=timezone.now() + timedelta(minutes=10))

        res = self.client.post("/api/v1/auth/verify-otp/", {
            "user_id": u.id, "code": "000000",
        })
        assert res.status_code == 400

    def test_unauthenticated_cannot_access_profile(self):
        res = self.client.get("/api/v1/auth/me/")
        assert res.status_code == 401

    def test_blocked_user_cannot_login(self):
        from apps.users.models import Role, User
        r, _ = Role.objects.get_or_create(name="patient")
        u = User.objects.create_user(
            phone="+237699800005", password="pass",
            role=r, is_active=True, is_verified=True, is_blocked=True)
        res = self.client.post("/api/v1/auth/login/", {
            "phone": "+237699800005", "password": "pass",
        })
        assert res.status_code == 400
