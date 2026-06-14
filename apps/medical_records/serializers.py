from rest_framework import serializers
from .models import VitalSign, Vaccination, Surgery, Hospitalization


class VitalSignSerializer(serializers.ModelSerializer):
    bp_status = serializers.SerializerMethodField()

    class Meta:
        model  = VitalSign
        fields = ["id","systolic_bp","diastolic_bp","bp_status","heart_rate",
                  "temperature","weight_kg","blood_glucose","spo2",
                  "respiratory_rate","notes","recorded_at"]
        read_only_fields = ["id","recorded_at"]

    def get_bp_status(self, obj):
        return obj.get_bp_status()


class VaccinationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Vaccination
        fields = ["id","vaccine_name","administered_at","next_dose_date",
                  "administered_by","batch_number","document","notes","created_at"]
        read_only_fields = ["id","created_at"]


class SurgerySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Surgery
        fields = ["id","surgery_name","surgery_date","hospital","surgeon",
                  "outcome","document","notes","created_at"]
        read_only_fields = ["id","created_at"]


class HospitalizationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Hospitalization
        fields = ["id","hospital_name","reason","admission_date","discharge_date",
                  "diagnosis","treatment","document","created_at"]
        read_only_fields = ["id","created_at"]
