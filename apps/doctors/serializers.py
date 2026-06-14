from rest_framework import serializers
from .models import (DoctorProfile, Specialty, DoctorLanguage,
                     DoctorSubSpecialty, DoctorDiploma, DoctorAvailability)


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model  = Specialty
        fields = ["id","name","description","icon_url"]


class DoctorLanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model  = DoctorLanguage
        fields = ["id","language"]


class DoctorDiplomaSerializer(serializers.ModelSerializer):
    class Meta:
        model  = DoctorDiploma
        fields = ["id","title","institution","year_obtained","document"]


class DoctorAvailabilitySerializer(serializers.ModelSerializer):
    day_label = serializers.CharField(source="get_day_of_week_display", read_only=True)

    class Meta:
        model  = DoctorAvailability
        fields = ["id","day_of_week","day_label","start_time","end_time","is_active"]


class DoctorProfileSerializer(serializers.ModelSerializer):
    specialty      = SpecialtySerializer(read_only=True)
    specialty_id   = serializers.PrimaryKeyRelatedField(
        queryset=Specialty.objects.all(), source="specialty", write_only=True, required=False)
    languages      = DoctorLanguageSerializer(many=True, read_only=True)
    diplomas       = DoctorDiplomaSerializer(many=True, read_only=True)
    availabilities = DoctorAvailabilitySerializer(many=True, read_only=True)
    full_name      = serializers.ReadOnlyField()

    class Meta:
        model  = DoctorProfile
        fields = [
            "id","user","full_name","first_name","last_name","gender","avatar",
            "license_number","specialty","specialty_id","years_experience","bio",
            "hospital_name","hospital_address","city","latitude","longitude",
            "consultation_fee","urgent_fee","night_fee",
            "is_available","is_verified","average_rating","total_reviews",
            "languages","diplomas","availabilities","created_at",
        ]
        read_only_fields = ["id","user","is_verified","average_rating","total_reviews","created_at"]


class DoctorListSerializer(serializers.ModelSerializer):
    """Version allégée pour les listes (performances)"""
    specialty = SpecialtySerializer(read_only=True)
    full_name = serializers.ReadOnlyField()

    class Meta:
        model  = DoctorProfile
        fields = [
            "id","full_name","avatar","specialty","city",
            "consultation_fee","is_available","average_rating",
            "total_reviews","years_experience",
        ]
