from rest_framework import serializers
from .models import DrugStock, DrugOrder, DrugOrderItem
from apps.prescriptions.serializers import MedicationSerializer
import uuid


class DrugStockSerializer(serializers.ModelSerializer):
    medication_detail = MedicationSerializer(source="medication", read_only=True)
    is_low_stock      = serializers.ReadOnlyField()

    class Meta:
        model  = DrugStock
        fields = ["id","medication","medication_detail","quantity","price",
                  "expiry_date","is_available","is_low_stock","updated_at"]


class DrugOrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model  = DrugOrderItem
        fields = ["id","medication","medication_name","quantity","unit_price","subtotal"]


class DrugOrderSerializer(serializers.ModelSerializer):
    items        = DrugOrderItemSerializer(many=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model  = DrugOrder
        fields = ["id","order_number","pharmacist","patient","prescription",
                  "status","status_label","total_amount","delivery_type",
                  "delivery_address","qr_code_url","notes","items","created_at"]
        read_only_fields = ["id","order_number","status","total_amount","qr_code_url","created_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        validated_data["order_number"] = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        order = DrugOrder.objects.create(**validated_data)
        total = 0
        for item_data in items_data:
            item_data["subtotal"] = item_data["quantity"] * item_data["unit_price"]
            total += item_data["subtotal"]
            DrugOrderItem.objects.create(order=order, **item_data)
        order.total_amount = total
        order.save(update_fields=["total_amount"])
        return order
