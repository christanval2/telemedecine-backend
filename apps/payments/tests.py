"""Tests — Module Payments."""
from django.test import TestCase
from rest_framework.test import APIClient
from decimal import Decimal
from unittest.mock import patch


def setup_user(phone="+237699014001"):
    from apps.users.models import Role, User
    r, _ = Role.objects.get_or_create(name="patient")
    return User.objects.create_user(
        phone=phone, password="pass",
        role=r, is_active=True, is_verified=True)


class TestWallet(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user   = setup_user()
        self.client.force_authenticate(user=self.user)

    def test_wallet_auto_created(self):
        res = self.client.get("/api/v1/payments/wallet/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["currency"], "XAF")

    def test_wallet_history_empty(self):
        res = self.client.get("/api/v1/payments/wallet/history/")
        self.assertEqual(res.status_code, 200)

    def test_credit_and_debit(self):
        from apps.payments.models import Wallet
        w = Wallet.objects.create(user=self.user, balance=Decimal("0"))
        w.credit(Decimal("5000"))
        self.assertEqual(w.balance, Decimal("5000"))
        w.debit(Decimal("2000"))
        self.assertEqual(w.balance, Decimal("3000"))

    def test_insufficient_funds_raises(self):
        from apps.payments.models import Wallet
        w = Wallet.objects.create(
            user=setup_user("+237699014002"), balance=Decimal("100"))
        with self.assertRaises(ValueError):
            w.debit(Decimal("5000"))


class TestTransactions(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user   = setup_user("+237699014003")
        self.client.force_authenticate(user=self.user)

    def test_transaction_history(self):
        res = self.client.get("/api/v1/payments/history/")
        self.assertEqual(res.status_code, 200)

    def test_payment_missing_phone_fails(self):
        res = self.client.post("/api/v1/payments/initiate/", {
            "amount":         5000,
            "payment_method": "mtn_momo",
            # phone_number manquant
        })
        self.assertEqual(res.status_code, 400)

    def test_mtn_webhook(self):
        res = self.client.post("/api/v1/payments/webhook/mtn/", {
            "externalId": "TXN-INEXISTANT-999",
            "status":     "SUCCESSFUL",
        }, format="json")
        self.assertIn(res.status_code, [200, 201])
