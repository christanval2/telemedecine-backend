from django.db import models
from apps.users.models import User


class PharmacistProfile(models.Model):
    user              = models.OneToOneField(User, on_delete=models.CASCADE,
                                              related_name="pharmacist_profile")
    first_name        = models.CharField(max_length=50, blank=True)
    last_name         = models.CharField(max_length=50, blank=True)
    avatar            = models.ImageField(upload_to="avatars/pharmacists/", null=True, blank=True)
    license_number    = models.CharField(max_length=50, unique=True)
    pharmacy_name     = models.CharField(max_length=150)
    pharmacy_address  = models.CharField(max_length=255, blank=True)
    city              = models.CharField(max_length=100, blank=True)
    latitude          = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    longitude         = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    phone             = models.CharField(max_length=20, blank=True)
    is_open_24h       = models.BooleanField(default=False)
    has_delivery      = models.BooleanField(default=False)
    delivery_radius_km= models.DecimalField(max_digits=5, decimal_places=2, default=5)
    is_verified       = models.BooleanField(default=False)
    created_at        = models.DateTimeField(auto_now_add=True)
    updated_at        = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "pharmacist_profiles"

    def __str__(self):
        return f"{self.pharmacy_name} — {self.first_name} {self.last_name}"


class PharmacyHours(models.Model):
    pharmacist  = models.ForeignKey(PharmacistProfile, on_delete=models.CASCADE,
                                     related_name="hours")
    day_of_week = models.IntegerField()
    open_time   = models.TimeField(null=True, blank=True)
    close_time  = models.TimeField(null=True, blank=True)
    is_closed   = models.BooleanField(default=False)

    class Meta:
        db_table = "pharmacy_hours"
