from rest_framework import serializers
from .models import Prescription, PrescriptionItem, Medication, MedicationReminder, MedicationIntakeLog


class MedicationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Medication
        fields = ["id","name_commercial","name_generic","category",
                  "description","indications","side_effects","dosage_forms",
                  "requires_prescription"]


class PrescriptionItemSerializer(serializers.ModelSerializer):
    medication_detail = MedicationSerializer(source="medication", read_only=True)
    dosage = serializers.CharField(allow_blank=True, required=False)
    frequency = serializers.CharField(allow_blank=True, required=False)
    duration_days = serializers.IntegerField(allow_null=True, required=False)
    quantity = serializers.IntegerField(allow_null=True, required=False)
    special_instructions = serializers.CharField(allow_blank=True, required=False)
    route = serializers.CharField(allow_blank=True, required=False)

    class Meta:
        model  = PrescriptionItem
        fields = ["id","medication","medication_detail","medication_name",
                  "dosage","frequency","duration_days","quantity",
                  "special_instructions","route"]


class PrescriptionSerializer(serializers.ModelSerializer):
    items        = PrescriptionItemSerializer(many=True)
    doctor_name  = serializers.CharField(source="doctor.full_name",  read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model  = Prescription
        fields = [
            "id","prescription_number","qr_code_url","doctor","doctor_name",
            "patient","patient_name","consultation","status","status_label",
            "notes","issued_at","valid_until","items",
        ]
        read_only_fields = ["id","prescription_number","qr_code_url","issued_at","doctor"]

    def validate(self, attrs):
        consultation = attrs.get("consultation")
        patient = attrs.get("patient")

        if consultation and patient and consultation.patient != patient:
            raise serializers.ValidationError({
                "patient": "Le patient ne correspond pas à cette consultation."
            })

        return attrs

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        from .utils import generate_prescription_number, generate_qr_code
        prescription = Prescription.objects.create(
            prescription_number=generate_prescription_number(),
            **validated_data
        )
        for item_data in items_data:
            PrescriptionItem.objects.create(prescription=prescription, **item_data)
        prescription.qr_code_url = generate_qr_code(prescription)
        prescription.save(update_fields=["qr_code_url"])
        return prescription


class MedicationReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model  = MedicationReminder
        fields = ["id","medication_name","reminder_time","days_of_week",
                  "start_date","end_date","is_active","created_at"]
        read_only_fields = ["id","created_at"]


class MedicationIntakeLogSerializer(serializers.ModelSerializer):
    class Meta:
        model  = MedicationIntakeLog
        fields = ["id","reminder","scheduled_at","taken_at","status","notes"]
