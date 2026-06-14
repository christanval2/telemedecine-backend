from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Transaction, Wallet, WalletTransaction, Invoice
from .serializers import (TransactionSerializer, InitiatePaymentSerializer,
                           WalletSerializer, WalletTransactionSerializer, InvoiceSerializer)
from .services import PaymentService

payment_svc = PaymentService()


class InitiatePaymentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = InitiatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        d = serializer.validated_data
        try:
            txn = payment_svc.initiate(
                user=request.user,
                amount=d["amount"],
                method=d["payment_method"],
                phone=d.get("phone_number",""),
                description=d["description"],
            )
            return Response(TransactionSerializer(txn).data, status=201)
        except Exception as e:
            return Response({"error": str(e)}, status=400)


class CheckPaymentStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, ref):
        txn = get_object_or_404(Transaction, transaction_ref=ref, user=request.user)
        if txn.status == "processing" and txn.gateway_reference:
            try:
                if txn.payment_method == "mtn_momo":
                    result = payment_svc.mtn.check_status(txn.gateway_reference)
                    if result["status"] == "success":
                        txn.status = "success"
                        txn.save()
                        # Créditer le wallet si recharge
                        if txn.type == "wallet_recharge":
                            wallet, _ = Wallet.objects.get_or_create(user=txn.user)
                            before = wallet.balance
                            wallet.credit(txn.amount)
                            WalletTransaction.objects.create(
                                wallet=wallet, transaction=txn, type="credit",
                                amount=txn.amount, balance_before=before,
                                balance_after=wallet.balance,
                            )
            except Exception:
                pass
        return Response(TransactionSerializer(txn).data)


class TransactionHistoryView(generics.ListAPIView):
    serializer_class   = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user).order_by("-created_at")


class WalletView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wallet, _ = Wallet.objects.get_or_create(user=request.user)
        return Response(WalletSerializer(wallet).data)


class WalletTransactionHistoryView(generics.ListAPIView):
    serializer_class   = WalletTransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WalletTransaction.objects.filter(
            wallet__user=self.request.user).order_by("-created_at")[:50]


class InvoiceListView(generics.ListAPIView):
    serializer_class   = InvoiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user).order_by("-issued_at")


class InvoiceDetailView(generics.RetrieveAPIView):
    serializer_class   = InvoiceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Invoice.objects.filter(user=self.request.user)


class MomoWebhookView(APIView):
    """Webhook MTN MoMo — met à jour le statut de la transaction"""
    permission_classes = []

    def post(self, request):
        ref    = request.data.get("externalId")
        status = request.data.get("status","").lower()
        if ref:
            Transaction.objects.filter(transaction_ref=ref).update(
                status="success" if status == "successful" else
                        "failed"  if status == "failed"     else "processing",
                gateway_response=request.data,
            )
        return Response({"message": "OK"})
