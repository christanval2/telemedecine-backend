from django.db import models
from apps.users.models import User


class Transaction(models.Model):
    TYPES    = [("consultation","Consultation"),("drug_order","Médicaments"),
                ("wallet_recharge","Recharge wallet")]
    METHODS  = [("mtn_momo","MTN MoMo"),("orange_money","Orange Money"),
                ("wallet","Wallet"),("cash","Espèces")]
    STATUSES = [("pending","En attente"),("processing","En cours"),
                ("success","Succès"),("failed","Échoué"),("refunded","Remboursé")]

    user               = models.ForeignKey(User, on_delete=models.CASCADE,
                                            related_name="transactions")
    transaction_ref    = models.CharField(max_length=50, unique=True)
    type               = models.CharField(max_length=30, choices=TYPES)
    amount             = models.DecimalField(max_digits=10, decimal_places=2)
    currency           = models.CharField(max_length=5, default="XAF")
    payment_method     = models.CharField(max_length=20, choices=METHODS)
    phone_number       = models.CharField(max_length=20, blank=True)
    status             = models.CharField(max_length=20, choices=STATUSES, default="pending")
    gateway_reference  = models.CharField(max_length=100, blank=True)
    gateway_response   = models.JSONField(default=dict, blank=True)
    description        = models.TextField(blank=True)
    created_at         = models.DateTimeField(auto_now_add=True)
    updated_at         = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "transactions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.transaction_ref} — {self.amount} XAF ({self.status})"


class Wallet(models.Model):
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name="wallet")
    balance    = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency   = models.CharField(max_length=5, default="XAF")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "wallets"

    def __str__(self):
        return f"Wallet de {self.user} — {self.balance} XAF"

    def credit(self, amount):
        self.balance += amount
        self.save(update_fields=["balance","updated_at"])

    def debit(self, amount):
        if self.balance < amount:
            raise ValueError("Solde insuffisant.")
        self.balance -= amount
        self.save(update_fields=["balance","updated_at"])


class WalletTransaction(models.Model):
    TYPES = [("credit","Crédit"),("debit","Débit")]

    wallet         = models.ForeignKey(Wallet, on_delete=models.CASCADE,
                                        related_name="wallet_transactions")
    transaction    = models.ForeignKey(Transaction, on_delete=models.SET_NULL,
                                        null=True, blank=True)
    type           = models.CharField(max_length=10, choices=TYPES)
    amount         = models.DecimalField(max_digits=10, decimal_places=2)
    balance_before = models.DecimalField(max_digits=10, decimal_places=2)
    balance_after  = models.DecimalField(max_digits=10, decimal_places=2)
    description    = models.TextField(blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "wallet_transactions"


class Invoice(models.Model):
    transaction    = models.OneToOneField(Transaction, on_delete=models.CASCADE,
                                           related_name="invoice")
    user           = models.ForeignKey(User, on_delete=models.CASCADE)
    invoice_number = models.CharField(max_length=30, unique=True)
    amount         = models.DecimalField(max_digits=10, decimal_places=2)
    pdf_url        = models.URLField(blank=True)
    issued_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "invoices"
