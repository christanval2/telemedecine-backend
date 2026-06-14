from rest_framework import serializers
from .models import PatientProfile, PatientAllergy, PatientChronicDisease, PatientMedicalHistory


class PatientAllergySerializer(serializers.ModelSerializer):
    class Meta:
        model  = PatientAllergy
        fields = ["id","allergen","severity","reaction","created_at"]
        read_only_fields = ["id","created_at"]


class PatientChronicDiseaseSerializer(serializers.ModelSerializer):
    class Meta:
        model  = PatientChronicDisease
        fields = ["id","disease_name","diagnosed_at","notes","created_at"]
        read_only_fields = ["id","created_at"]


class PatientMedicalHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model  = PatientMedicalHistory
        fields = ["id","type","condition","relation","year","notes","created_at"]
        read_only_fields = ["id","created_at"]


class PatientProfileSerializer(serializers.ModelSerializer):
    allergies        = PatientAllergySerializer(many=True, read_only=True)
    chronic_diseases = PatientChronicDiseaseSerializer(many=True, read_only=True)
    medical_history  = PatientMedicalHistorySerializer(many=True, read_only=True)
    bmi              = serializers.ReadOnlyField()
    full_name        = serializers.ReadOnlyField()

    class Meta:
        model  = PatientProfile
        fields = [
            "id","user","first_name","last_name","full_name","date_of_birth",
            "gender","avatar","city","neighborhood","latitude","longitude",
            "blood_type","height_cm","weight_kg","bmi","preferred_language",
            "insurance_number","insurance_company",
            "emergency_contact_name","emergency_contact_phone",
            "allergies","chronic_diseases","medical_history",
            "created_at","updated_at",
        ]
        read_only_fields = ["id","user","created_at","updated_at"]


class PatientProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = PatientProfile
        fields = [
            "first_name","last_name","date_of_birth","gender","avatar",
            "city","neighborhood","latitude","longitude","blood_type",
            "height_cm","weight_kg","preferred_language","insurance_number",
            "insurance_company","emergency_contact_name","emergency_contact_phone",
        ]
