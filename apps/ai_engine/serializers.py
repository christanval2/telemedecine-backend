from rest_framework import serializers
from .models import AISymptomSession, AIDiagnosis, AIRecommendation, AIImageAnalysis, MedicalImage


class SymptomInputSerializer(serializers.Serializer):
    symptoms_text = serializers.CharField(min_length=5)
    context       = serializers.DictField(required=False, default=dict)


class AIDiagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model  = AIDiagnosis
        fields = ["rank","disease_name","probability"]


class AIRecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = AIRecommendation
        fields = ["urgency_level","recommendation","advice_text","first_aid_tips"]


class SymptomResultSerializer(serializers.Serializer):
    session_id    = serializers.IntegerField()
    diagnoses     = serializers.ListField()
    urgency_level = serializers.CharField()
    urgency_label = serializers.CharField()
    advice        = serializers.CharField()
    created_at    = serializers.DateTimeField()


class ImageAnalysisSerializer(serializers.Serializer):
    image = serializers.ImageField()


class ImageResultSerializer(serializers.Serializer):
    image_id      = serializers.IntegerField()
    is_positive   = serializers.BooleanField(required=False)
    confidence    = serializers.FloatField(required=False)
    recommendation= serializers.CharField()


class SessionHistorySerializer(serializers.ModelSerializer):
    diagnoses      = AIDiagnosisSerializer(many=True, read_only=True)
    recommendation = AIRecommendationSerializer(read_only=True)

    class Meta:
        model  = AISymptomSession
        fields = ["id","symptoms_text","severity_level","diagnoses","recommendation","created_at"]
