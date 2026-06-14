from django.db import models
from apps.patients.models import PatientProfile
from apps.users.models import User


class VitalSign(models.Model):
    patient          = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                          related_name="vital_signs")
    recorded_by      = models.ForeignKey(User, on_delete=models.SET_NULL,
                                          null=True, blank=True)
    systolic_bp      = models.IntegerField(null=True, blank=True)
    diastolic_bp     = models.IntegerField(null=True, blank=True)
    heart_rate       = models.IntegerField(null=True, blank=True)
    temperature      = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    weight_kg        = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    blood_glucose    = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    spo2             = models.IntegerField(null=True, blank=True)
    respiratory_rate = models.IntegerField(null=True, blank=True)
    notes            = models.TextField(blank=True)
    recorded_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "vital_signs"
        ordering = ["-recorded_at"]

    def get_bp_status(self):
        if not self.systolic_bp or not self.diastolic_bp:
            return "unknown"
        if self.systolic_bp >= 140 or self.diastolic_bp >= 90:
            return "high"
        if self.systolic_bp < 90 or self.diastolic_bp < 60:
            return "low"
        return "normal"


class Vaccination(models.Model):
    patient        = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                        related_name="vaccinations")
    vaccine_name   = models.CharField(max_length=100)
    administered_at= models.DateField()
    next_dose_date = models.DateField(null=True, blank=True)
    administered_by= models.CharField(max_length=100, blank=True)
    batch_number   = models.CharField(max_length=50, blank=True)
    document       = models.FileField(upload_to="documents/vaccinations/", null=True, blank=True)
    notes          = models.TextField(blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "vaccinations"
        ordering = ["-administered_at"]


class Surgery(models.Model):
    patient      = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                      related_name="surgeries")
    surgery_name = models.CharField(max_length=150)
    surgery_date = models.DateField(null=True, blank=True)
    hospital     = models.CharField(max_length=150, blank=True)
    surgeon      = models.CharField(max_length=100, blank=True)
    outcome      = models.TextField(blank=True)
    document     = models.FileField(upload_to="documents/surgeries/", null=True, blank=True)
    notes        = models.TextField(blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "surgeries"


class Hospitalization(models.Model):
    patient        = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                        related_name="hospitalizations")
    hospital_name  = models.CharField(max_length=150)
    reason         = models.TextField(blank=True)
    admission_date = models.DateField(null=True, blank=True)
    discharge_date = models.DateField(null=True, blank=True)
    diagnosis      = models.TextField(blank=True)
    treatment      = models.TextField(blank=True)
    document       = models.FileField(upload_to="documents/hospitalizations/", null=True, blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "hospitalizations"
