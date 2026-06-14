from django.urls import path
from . import views

urlpatterns = [
    path("initiate/",                views.InitiatePaymentView.as_view(),          name="payment-initiate"),
    path("status/<str:ref>/",        views.CheckPaymentStatusView.as_view(),        name="payment-status"),
    path("history/",                 views.TransactionHistoryView.as_view(),        name="payment-history"),
    path("wallet/",                  views.WalletView.as_view(),                    name="wallet"),
    path("wallet/history/",          views.WalletTransactionHistoryView.as_view(),  name="wallet-history"),
    path("invoices/",                views.InvoiceListView.as_view(),               name="invoice-list"),
    path("invoices/<int:pk>/",       views.InvoiceDetailView.as_view(),             name="invoice-detail"),
    path("webhook/mtn/",             views.MomoWebhookView.as_view(),               name="webhook-mtn"),
]
