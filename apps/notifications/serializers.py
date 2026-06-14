from rest_framework import serializers
from .models import Notification, PushToken, EpidemicAlert


class NotificationSerializer(serializers.ModelSerializer):
    type_label = serializers.CharField(source="get_type_display", read_only=True)

    class Meta:
        model  = Notification
        fields = ["id","type","type_label","title","body","data","is_read","sent_via","created_at"]


class PushTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model  = PushToken
        fields = ["id","token","platform","is_active"]


class EpidemicAlertSerializer(serializers.ModelSerializer):
    severity_label = serializers.CharField(source="get_severity_display", read_only=True)

    class Meta:
        model  = EpidemicAlert
        fields = ["id","disease","region","city","severity","severity_label",
                  "message","source","starts_at","ends_at"]
