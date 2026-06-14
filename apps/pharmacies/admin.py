from django.contrib import admin
from .models import DrugStock, DrugOrder, DrugOrderItem


class OrderItemInline(admin.TabularInline):
    model = DrugOrderItem
    extra = 0
    readonly_fields = ["subtotal"]


@admin.register(DrugStock)
class DrugStockAdmin(admin.ModelAdmin):
    list_display  = ["medication", "pharmacist", "quantity", "price",
                     "is_available", "expiry_date"]
    list_filter   = ["is_available"]
    search_fields = ["medication__name_commercial", "pharmacist__pharmacy_name"]


@admin.register(DrugOrder)
class DrugOrderAdmin(admin.ModelAdmin):
    list_display  = ["order_number", "patient", "pharmacist", "status",
                     "total_amount", "delivery_type", "created_at"]
    list_filter   = ["status", "delivery_type"]
    search_fields = ["order_number", "patient__first_name"]
    inlines       = [OrderItemInline]
    readonly_fields = ["order_number", "total_amount", "created_at"]
