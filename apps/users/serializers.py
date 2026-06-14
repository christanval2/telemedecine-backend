from rest_framework import serializers
from django.contrib.auth import authenticate
from django.utils import timezone
from datetime import timedelta
from .models import User, Role, OTPCode


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Role
        fields = ["id", "name"]


class UserSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)

    class Meta:
        model  = User
        fields = ["id", "phone", "email", "role", "is_active",
                  "is_verified", "created_at"]
        read_only_fields = ["id", "is_active", "is_verified", "created_at"]


class RegisterSerializer(serializers.ModelSerializer):
    password   = serializers.CharField(write_only=True, min_length=8)
    role_name  = serializers.ChoiceField(
        choices=[Role.PATIENT, Role.DOCTOR, Role.PHARMACIST],
        write_only=True
    )

    class Meta:
        model  = User
        fields = ["phone", "email", "password", "role_name"]

    def validate(self, attrs):
        if not attrs.get("phone") and not attrs.get("email"):
            raise serializers.ValidationError("Téléphone ou email requis.")
        return attrs

    def create(self, validated_data):
        role_name = validated_data.pop("role_name")
        role, _   = Role.objects.get_or_create(name=role_name)
        return User.objects.create_user(role=role, **validated_data)


class LoginSerializer(serializers.Serializer):
    phone    = serializers.CharField(required=False, allow_blank=True)
    email    = serializers.EmailField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        phone    = attrs.get("phone")
        email    = attrs.get("email")
        password = attrs.get("password")
        identifier = phone or email
        if not identifier:
            raise serializers.ValidationError("Téléphone ou email requis.")
        user = authenticate(
            request=self.context.get("request"),
            username=identifier,
            password=password
        )
        if not user:
            raise serializers.ValidationError("Identifiants incorrects.")
        if user.is_blocked:
            raise serializers.ValidationError("Compte suspendu.")
        attrs["user"] = user
        return attrs


class OTPVerifySerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    code    = serializers.CharField(max_length=6)

    def validate(self, attrs):
        try:
            user = User.objects.get(id=attrs["user_id"])
        except User.DoesNotExist:
            raise serializers.ValidationError("Utilisateur introuvable.")
        otp = OTPCode.objects.filter(
            user=user, code=attrs["code"],
            is_used=False, expires_at__gt=timezone.now()
        ).last()
        if not otp:
            raise serializers.ValidationError("Code OTP invalide ou expiré.")
        otp.is_used = True
        otp.save()
        attrs["user"] = user
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_old_password(self, value):
        user = self.context["request"].user
        if not user.check_password(value):
            raise serializers.ValidationError("Ancien mot de passe incorrect.")
        return value
