from rest_framework import serializers
from .models import PharmacistProfile, PharmacyHours


class PharmacyHoursSerializer(serializers.ModelSerializer):
    DAYS = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]
    day_label = serializers.SerializerMethodField()

    class Meta:
        model  = PharmacyHours
        fields = ["id","day_of_week","day_label","open_time","close_time","is_closed"]

    def get_day_label(self, obj):
        return self.DAYS[obj.day_of_week] if 0 <= obj.day_of_week <= 6 else ""


class PharmacistProfileSerializer(serializers.ModelSerializer):
    hours = PharmacyHoursSerializer(many=True, read_only=True)

    class Meta:
        model  = PharmacistProfile
        fields = [
            "id","user","first_name","last_name","avatar","license_number",
            "pharmacy_name","pharmacy_address","city","latitude","longitude",
            "phone","is_open_24h","has_delivery","delivery_radius_km",
            "is_verified","hours","created_at",
        ]
        read_only_fields = ["id","user","is_verified","created_at"]
