from django.db import models
from apps.doctors.models import Specialty


class HealthFacility(models.Model):
    TYPES = [
        ("hospital",      "Hôpital"),
        ("clinic",        "Clinique"),
        ("pharmacy",      "Pharmacie"),
        ("laboratory",    "Laboratoire"),
        ("health_center", "Centre de santé"),
        ("maternity",     "Maternité"),
    ]

    name          = models.CharField(max_length=150)
    type          = models.CharField(max_length=20, choices=TYPES)
    address       = models.CharField(max_length=255, blank=True)
    city          = models.CharField(max_length=100)
    region        = models.CharField(max_length=100, blank=True)
    latitude      = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    longitude     = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    phone         = models.CharField(max_length=20, blank=True)
    email         = models.EmailField(blank=True)
    website       = models.URLField(blank=True)
    is_open_24h   = models.BooleanField(default=False)
    has_emergency = models.BooleanField(default=False)
    is_active     = models.BooleanField(default=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table     = "health_facilities"
        verbose_name = "Établissement de santé"
        ordering     = ["city", "name"]

    def __str__(self):
        return f"{self.name} ({self.city})"


class FacilityHours(models.Model):
    facility    = models.ForeignKey(HealthFacility, on_delete=models.CASCADE,
                                     related_name="hours")
    day_of_week = models.IntegerField()
    open_time   = models.TimeField(null=True, blank=True)
    close_time  = models.TimeField(null=True, blank=True)
    is_closed   = models.BooleanField(default=False)

    class Meta:
        db_table = "facility_hours"


class FacilitySpecialty(models.Model):
    facility  = models.ForeignKey(HealthFacility, on_delete=models.CASCADE,
                                   related_name="specialties")
    specialty = models.ForeignKey(Specialty, on_delete=models.CASCADE)

    class Meta:
        db_table        = "facility_specialties"
        unique_together = [("facility","specialty")]
