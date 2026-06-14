from django.contrib import admin
from .models import Transaction, Wallet, WalletTransaction, Invoice


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display  = ["transaction_ref", "user", "type", "amount",
                     "payment_method", "status", "created_at"]
    list_filter   = ["status", "payment_method", "type"]
    search_fields = ["transaction_ref", "user__phone"]
    readonly_fields = ["transaction_ref", "gateway_response", "created_at"]


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display  = ["user", "balance", "currency", "updated_at"]
    search_fields = ["user__phone"]
    readonly_fields = ["updated_at"]


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display  = ["invoice_number", "user", "amount", "issued_at"]
    search_fields = ["invoice_number", "user__phone"]
    readonly_fields = ["invoice_number", "issued_at"]
