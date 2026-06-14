from rest_framework import serializers
from .models import HealthFacility, FacilityHours, FacilitySpecialty
from apps.doctors.serializers import SpecialtySerializer


class FacilityHoursSerializer(serializers.ModelSerializer):
    DAYS = ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"]
    day_label = serializers.SerializerMethodField()

    class Meta:
        model  = FacilityHours
        fields = ["id","day_of_week","day_label","open_time","close_time","is_closed"]

    def get_day_label(self, obj):
        return self.DAYS[obj.day_of_week] if 0 <= obj.day_of_week <= 6 else ""


class HealthFacilitySerializer(serializers.ModelSerializer):
    type_label  = serializers.CharField(source="get_type_display", read_only=True)
    hours       = FacilityHoursSerializer(many=True, read_only=True)
    specialties = serializers.SerializerMethodField()
    distance_km = serializers.SerializerMethodField()

    class Meta:
        model  = HealthFacility
        fields = [
            "id","name","type","type_label","address","city","region",
            "latitude","longitude","phone","email","website",
            "is_open_24h","has_emergency","is_active",
            "hours","specialties","distance_km",
        ]

    def get_specialties(self, obj):
        return [fs.specialty.name for fs in obj.specialties.select_related("specialty")]

    def get_distance_km(self, obj):
        """Calcule la distance depuis la position de l'utilisateur si fournie."""
        request = self.context.get("request")
        if not request:
            return None
        try:
            lat  = float(request.query_params.get("lat", 0))
            lng  = float(request.query_params.get("lng", 0))
            if not lat or not lng or not obj.latitude or not obj.longitude:
                return None
            from math import radians, sin, cos, sqrt, atan2
            R    = 6371
            dlat = radians(float(obj.latitude)  - lat)
            dlng = radians(float(obj.longitude) - lng)
            a    = sin(dlat/2)**2 + cos(radians(lat))*cos(radians(float(obj.latitude)))*sin(dlng/2)**2
            return round(R * 2 * atan2(sqrt(a), sqrt(1-a)), 2)
        except Exception:
            return None
