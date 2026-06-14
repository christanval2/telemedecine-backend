from rest_framework import serializers
from .models import Transaction, Wallet, WalletTransaction, Invoice


class TransactionSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    method_label = serializers.CharField(source="get_payment_method_display", read_only=True)

    class Meta:
        model  = Transaction
        fields = ["id","transaction_ref","type","amount","currency","payment_method",
                  "method_label","phone_number","status","status_label",
                  "description","created_at"]
        read_only_fields = ["id","transaction_ref","status","created_at"]


class InitiatePaymentSerializer(serializers.Serializer):
    amount         = serializers.DecimalField(max_digits=10, decimal_places=2)
    payment_method = serializers.ChoiceField(choices=["mtn_momo","orange_money","wallet"])
    phone_number   = serializers.CharField(required=False, allow_blank=True)
    description    = serializers.CharField(required=False, default="Paiement CamerDoc")

    def validate(self, attrs):
        method = attrs["payment_method"]
        if method in ("mtn_momo","orange_money") and not attrs.get("phone_number"):
            raise serializers.ValidationError("Numéro de téléphone requis pour Mobile Money.")
        return attrs


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Wallet
        fields = ["id","balance","currency","updated_at"]
        read_only_fields = ["id","balance","updated_at"]


class WalletTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model  = WalletTransaction
        fields = ["id","type","amount","balance_before","balance_after","description","created_at"]


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Invoice
        fields = ["id","invoice_number","amount","pdf_url","issued_at"]
