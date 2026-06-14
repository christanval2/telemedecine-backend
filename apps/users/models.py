"""
CamerDoc - Modèles Utilisateurs
"""
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from .managers import UserManager


class Role(models.Model):
    PATIENT     = 'patient'
    DOCTOR      = 'doctor'
    PHARMACIST  = 'pharmacist'
    ADMIN       = 'admin'

    ROLE_CHOICES = [
        (PATIENT,    'Patient'),
        (DOCTOR,     'Médecin'),
        (PHARMACIST, 'Pharmacien'),
        (ADMIN,      'Administrateur'),
    ]

    name        = models.CharField(max_length=20, unique=True, choices=ROLE_CHOICES)
    description = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin):
    phone           = models.CharField(max_length=20, unique=True, null=True, blank=True)
    email           = models.EmailField(unique=True, null=True, blank=True)
    role            = models.ForeignKey(Role, on_delete=models.PROTECT, related_name='users')
    is_active       = models.BooleanField(default=False)
    is_verified     = models.BooleanField(default=False)
    is_blocked      = models.BooleanField(default=False)
    is_staff        = models.BooleanField(default=False)
    last_login      = models.DateTimeField(null=True, blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    USERNAME_FIELD  = 'phone'
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        db_table = 'users'
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return self.phone or self.email or f'User #{self.id}'

    @property
    def is_patient(self):
        return self.role.name == Role.PATIENT

    @property
    def is_doctor(self):
        return self.role.name == Role.DOCTOR

    @property
    def is_pharmacist(self):
        return self.role.name == Role.PHARMACIST


class OTPCode(models.Model):
    REGISTRATION    = 'registration'
    LOGIN           = 'login'
    RESET_PASSWORD  = 'reset_password'

    TYPE_CHOICES = [
        (REGISTRATION,   'Inscription'),
        (LOGIN,          'Connexion'),
        (RESET_PASSWORD, 'Réinitialisation'),
    ]

    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otp_codes')
    code        = models.CharField(max_length=6)
    type        = models.CharField(max_length=20, choices=TYPE_CHOICES)
    is_used     = models.BooleanField(default=False)
    expires_at  = models.DateTimeField()
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'otp_codes'

    def is_valid(self):
        return not self.is_used and self.expires_at > timezone.now()


class RefreshToken(models.Model):
    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='refresh_tokens')
    token       = models.TextField(unique=True)
    device_info = models.CharField(max_length=255, blank=True)
    ip_address  = models.GenericIPAddressField(null=True)
    expires_at  = models.DateTimeField()
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'refresh_tokens'


class LoginHistory(models.Model):
    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_history')
    ip_address  = models.GenericIPAddressField(null=True)
    device_info = models.CharField(max_length=255, blank=True)
    location    = models.CharField(max_length=100, blank=True)
    status      = models.CharField(max_length=20)  # success | failed
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'login_history'
