"""Tests — Module Paiements"""
from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch, MagicMock
from decimal import Decimal


class TestWallet(TestCase):
    def setUp(self):
        self.client = APIClient()
        from apps.users.models import Role, User
        role, _ = Role.objects.get_or_create(name=Role.PATIENT)
        self.user = User.objects.create_user(
            phone="+237699222001", password="pass",
            role=role, is_active=True, is_verified=True)

    def test_get_wallet_creates_if_not_exists(self):
        self.client.force_authenticate(user=self.user)
        res = self.client.get("/api/v1/payments/wallet/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Decimal(res.data["balance"]), Decimal("0.00"))

    def test_wallet_credit_debit(self):
        from apps.payments.models import Wallet
        wallet = Wallet.objects.create(user=self.user, balance=0)
        wallet.credit(10000)
        self.assertEqual(wallet.balance, 10000)
        wallet.debit(3000)
        self.assertEqual(wallet.balance, 7000)

    def test_wallet_debit_insufficient_balance(self):
        from apps.payments.models import Wallet
        wallet = Wallet.objects.create(user=self.user, balance=1000)
        with self.assertRaises(ValueError):
            wallet.debit(5000)

    @patch("apps.payments.views.payment_svc")
    def test_initiate_mtn_momo_payment(self, mock_svc):
        from apps.payments.models import Transaction
        mock_txn = MagicMock()
        mock_txn.id = 1
        mock_txn.transaction_ref = "TXN-TEST-001"
        mock_txn.amount = Decimal("5000")
        mock_txn.status = "processing"
        mock_txn.payment_method = "mtn_momo"
        mock_txn.phone_number = "+237699222001"
        mock_txn.description = "Test"
        mock_txn.currency = "XAF"
        mock_txn.type = "consultation"
        mock_txn.created_at = None
        mock_svc.initiate.return_value = mock_txn

        self.client.force_authenticate(user=self.user)
        data = {
            "amount":         5000,
            "payment_method": "mtn_momo",
            "phone_number":   "+237699222001",
            "description":    "Consultation Dr. Mbock",
        }
        res = self.client.post("/api/v1/payments/initiate/", data)
        self.assertEqual(res.status_code, 201)
        mock_svc.initiate.assert_called_once()
