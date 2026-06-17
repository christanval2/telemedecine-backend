from rest_framework import serializers
from apps.users.serializers import UserSerializer
from apps.users.models import User, Role
from .models import AdminAction, SystemLog, AppSetting


class AdminActionSerializer(serializers.ModelSerializer):
    admin_name = serializers.CharField(source="admin.phone", read_only=True)

    class Meta:
        model  = AdminAction
        fields = ["id","admin","admin_name","action","target_type",
                  "target_id","details","created_at"]
        read_only_fields = ["id","created_at"]


class SystemLogSerializer(serializers.ModelSerializer):
    class Meta:
        model  = SystemLog
        fields = ["id","level","service","message","details","user","created_at"]
        read_only_fields = ["id","created_at"]


class AppSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model  = AppSetting
        fields = ["id","key","value","description","updated_at"]
        read_only_fields = ["id","updated_at"]


class UserAdminSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source="role.name", read_only=True)

    class Meta:
        model  = User
        fields = ["id","phone","email","role_name","is_active",
                  "is_verified","is_blocked","created_at","last_login"]


class RoleAdminSerializer(serializers.ModelSerializer):
    users_count = serializers.SerializerMethodField()

    class Meta:
        model  = Role
        fields = ["id","name","description","users_count"]

    def get_users_count(self, obj):
        return obj.users.count()


class DashboardStatsSerializer(serializers.Serializer):
    total_patients       = serializers.IntegerField()
    total_doctors        = serializers.IntegerField()
    total_pharmacists    = serializers.IntegerField()
    total_consultations  = serializers.IntegerField()
    consultations_today  = serializers.IntegerField()
    total_prescriptions  = serializers.IntegerField()
    total_transactions   = serializers.IntegerField()
    revenue_total_xaf    = serializers.DecimalField(max_digits=15, decimal_places=2)
    top_diseases         = serializers.ListField()
    new_users_this_week  = serializers.IntegerField()
