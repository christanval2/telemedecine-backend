from django.urls import path
from . import views

urlpatterns = [
    path("stock/me/",                        views.MyStockView.as_view(),              name="my-stock"),
    path("stock/me/<int:pk>/",               views.StockDetailView.as_view(),          name="stock-detail"),
    path("stock/low-alert/",                 views.LowStockAlertView.as_view(),        name="low-stock"),
    path("<int:pharmacist_id>/stock/",       views.DrugStockListView.as_view(),        name="pharmacy-stock"),
    path("orders/",                          views.OrderListView.as_view(),            name="order-list"),
    path("orders/create/",                   views.OrderCreateView.as_view(),          name="order-create"),
    path("orders/<int:pk>/status/",          views.OrderUpdateStatusView.as_view(),    name="order-status"),
]
