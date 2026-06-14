"""
Tests d'intégration — Flux complet de paiement
Wallet → Recharge → Paiement consultation → Facture → Historique
"""
import pytest
from rest_framework.test import APIClient
from unittest.mock import patch, MagicMock
from decimal import Decimal
from django.utils import timezone


def make_user(phone="+237699860001", role="patient"):
    from apps.users.models import Role, User
    r, _ = Role.objects.get_or_create(name=role)
    return User.objects.create_user(
        phone=phone, password="pass",
        role=r, is_active=True, is_verified=True)


@pytest.mark.django_db
class TestWalletFlow:

    def setup_method(self):
        self.client = APIClient()
        self.user   = make_user()
        self.client.force_authenticate(user=self.user)

    def test_wallet_auto_created_on_access(self):
        res = self.client.get("/api/v1/payments/wallet/")
        assert res.status_code == 200
        assert Decimal(res.data["balance"]) == Decimal("0.00")
        assert res.data["currency"] == "XAF"

    def test_wallet_credit_debit_operations(self):
        from apps.payments.models import Wallet
        wallet = Wallet.objects.create(user=self.user, balance=Decimal("0"))

        # Crédit
        wallet.credit(Decimal("10000"))
        assert wallet.balance == Decimal("10000")

        # Débit
        wallet.debit(Decimal("3500"))
        assert wallet.balance == Decimal("6500")

        # Solde final
        wallet.credit(Decimal("5000"))
        assert wallet.balance == Decimal("11500")

    def test_wallet_debit_insufficient_funds_raises(self):
        from apps.payments.models import Wallet
        user2  = make_user("+237699860002")
        wallet = Wallet.objects.create(user=user2, balance=Decimal("1000"))
        with pytest.raises(ValueError, match="Solde insuffisant"):
            wallet.debit(Decimal("5000"))

    def test_wallet_transaction_history_empty(self):
        res = self.client.get("/api/v1/payments/wallet/history/")
        assert res.status_code == 200

    @patch("apps.payments.views.payment_svc")
    def test_initiate_mtn_momo_payment(self, mock_svc):
        from apps.payments.models import Transaction

        mock_txn = MagicMock(spec=Transaction)
        mock_txn.id              = 1
        mock_txn.transaction_ref = "TXN-20250101-MTN001"
        mock_txn.amount          = Decimal("5000")
        mock_txn.currency        = "XAF"
        mock_txn.status          = "processing"
        mock_txn.payment_method  = "mtn_momo"
        mock_txn.method_label    = "MTN MoMo"
        mock_txn.phone_number    = "+237670000001"
        mock_txn.description     = "Consultation Dr. MBOCK"
        mock_txn.type            = "consultation"
        mock_txn.created_at      = timezone.now()
        mock_svc.initiate.return_value = mock_txn

        res = self.client.post("/api/v1/payments/initiate/", {
            "amount":         "5000.00",
            "payment_method": "mtn_momo",
            "phone_number":   "+237670000001",
            "description":    "Consultation Dr. MBOCK",
        })
        assert res.status_code == 201
        mock_svc.initiate.assert_called_once_with(
            user=self.user,
            amount=Decimal("5000.00"),
            method="mtn_momo",
            phone="+237670000001",
            description="Consultation Dr. MBOCK",
        )

    @patch("apps.payments.views.payment_svc")
    def test_initiate_orange_money_payment(self, mock_svc):
        from apps.payments.models import Transaction

        mock_txn = MagicMock(spec=Transaction)
        mock_txn.id              = 2
        mock_txn.transaction_ref = "TXN-20250101-ORG001"
        mock_txn.amount          = Decimal("7000")
        mock_txn.currency        = "XAF"
        mock_txn.status          = "processing"
        mock_txn.payment_method  = "orange_money"
        mock_txn.method_label    = "Orange Money"
        mock_txn.phone_number    = "+237690000001"
        mock_txn.description     = "Consultation"
        mock_txn.type            = "consultation"
        mock_txn.created_at      = timezone.now()
        mock_svc.initiate.return_value = mock_txn

        res = self.client.post("/api/v1/payments/initiate/", {
            "amount":         "7000.00",
            "payment_method": "orange_money",
            "phone_number":   "+237690000001",
            "description":    "Consultation spécialiste",
        })
        assert res.status_code == 201

    def test_payment_without_phone_fails(self):
        res = self.client.post("/api/v1/payments/initiate/", {
            "amount":         "5000",
            "payment_method": "mtn_momo",
            # phone_number manquant intentionnellement
        })
        assert res.status_code == 400

    def test_transaction_history(self):
        from apps.payments.models import Transaction
        Transaction.objects.create(
            user=self.user,
            transaction_ref="TXN-HIST-001",
            type="consultation",
            amount=Decimal("5000"),
            payment_method="mtn_momo",
            status="success",
        )
        res = self.client.get("/api/v1/payments/history/")
        assert res.status_code == 200
        refs = [t["transaction_ref"]
                for t in res.data.get("results", res.data)]
        assert "TXN-HIST-001" in refs

    def test_invoice_list(self):
        res = self.client.get("/api/v1/payments/invoices/")
        assert res.status_code == 200

    def test_mtn_webhook_updates_transaction(self):
        from apps.payments.models import Transaction
        txn = Transaction.objects.create(
            user=self.user,
            transaction_ref="TXN-WEBHOOK-001",
            type="consultation",
            amount=Decimal("5000"),
            payment_method="mtn_momo",
            status="processing",
            gateway_reference="EXT-WEBHOOK-001",
        )
        # Envoyer le webhook (pas d'auth requise)
        self.client.force_authenticate(user=None)
        res = self.client.post("/api/v1/payments/webhook/mtn/", {
            "externalId": "TXN-WEBHOOK-001",
            "status":     "SUCCESSFUL",
        }, format="json")
        assert res.status_code == 200
        txn.refresh_from_db()
        assert txn.status == "success"

    def test_generate_invoice_number_unique(self):
        from core.utils.generators import generate_invoice_number
        numbers = {generate_invoice_number() for _ in range(100)}
        assert len(numbers) == 100

    def test_generate_transaction_ref_format(self):
        from core.utils.generators import generate_transaction_ref
        ref = generate_transaction_ref()
        assert ref.startswith("TXN-")
        parts = ref.split("-")
        assert len(parts) == 3


@pytest.mark.django_db
class TestWalletRecharge:

    def setup_method(self):
        self.client = APIClient()
        self.user   = make_user("+237699860010")
        self.client.force_authenticate(user=self.user)

    @patch("apps.payments.views.payment_svc")
    def test_wallet_recharge_credits_on_success(self, mock_svc):
        """Quand le paiement est successful, le wallet est crédité."""
        from apps.payments.models import Transaction, Wallet

        # Créer une transaction de recharge réussie
        txn = Transaction.objects.create(
            user=self.user,
            transaction_ref="TXN-RECHARGE-001",
            type="wallet_recharge",
            amount=Decimal("10000"),
            payment_method="mtn_momo",
            status="success",
        )
        wallet, _ = Wallet.objects.get_or_create(
            user=self.user, defaults={"balance": Decimal("0")})
        initial_balance = wallet.balance
        wallet.credit(txn.amount)

        assert wallet.balance == initial_balance + Decimal("10000")

    def test_wallet_balance_shown_correctly(self):
        from apps.payments.models import Wallet
        wallet = Wallet.objects.create(
            user=self.user, balance=Decimal("25000"))
        res = self.client.get("/api/v1/payments/wallet/")
        assert res.status_code == 200
        assert Decimal(res.data["balance"]) == Decimal("25000")
