from django.db import models
from apps.users.models import User


class PatientProfile(models.Model):
    BLOOD_TYPES = [("A+","A+"),("A-","A-"),("B+","B+"),("B-","B-"),
                   ("AB+","AB+"),("AB-","AB-"),("O+","O+"),("O-","O-")]
    GENDERS     = [("male","Homme"),("female","Femme"),("other","Autre")]

    user                    = models.OneToOneField(User, on_delete=models.CASCADE,
                                                   related_name="patient_profile")
    first_name              = models.CharField(max_length=50, blank=True)
    last_name               = models.CharField(max_length=50, blank=True)
    date_of_birth           = models.DateField(null=True, blank=True)
    gender                  = models.CharField(max_length=10, choices=GENDERS, blank=True)
    avatar                  = models.ImageField(upload_to="avatars/patients/", null=True, blank=True)
    city                    = models.CharField(max_length=100, blank=True)
    neighborhood            = models.CharField(max_length=100, blank=True)
    latitude                = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    longitude               = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    blood_type              = models.CharField(max_length=5, choices=BLOOD_TYPES, blank=True)
    height_cm               = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    weight_kg               = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    preferred_language      = models.CharField(max_length=5, default="fr")
    insurance_number        = models.CharField(max_length=50, blank=True)
    insurance_company       = models.CharField(max_length=100, blank=True)
    emergency_contact_name  = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    created_at              = models.DateTimeField(auto_now_add=True)
    updated_at              = models.DateTimeField(auto_now=True)

    class Meta:
        db_table     = "patient_profiles"
        verbose_name = "Profil patient"

    def __str__(self):
        return f"{self.first_name} {self.last_name}" or f"Patient #{self.id}"

    @property
    def bmi(self):
        if self.height_cm and self.weight_kg:
            h = float(self.height_cm) / 100
            return round(float(self.weight_kg) / (h * h), 1)
        return None

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()


class PatientAllergy(models.Model):
    SEVERITIES = [("mild","Léger"),("moderate","Modéré"),("severe","Sévère")]

    patient    = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                   related_name="allergies")
    allergen   = models.CharField(max_length=100)
    severity   = models.CharField(max_length=20, choices=SEVERITIES)
    reaction   = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "patient_allergies"

    def __str__(self):
        return f"{self.patient} — {self.allergen}"


class PatientChronicDisease(models.Model):
    patient      = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                     related_name="chronic_diseases")
    disease_name = models.CharField(max_length=100)
    diagnosed_at = models.DateField(null=True, blank=True)
    notes        = models.TextField(blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "patient_chronic_diseases"


class PatientMedicalHistory(models.Model):
    TYPES = [("personal","Personnel"),("family","Familial")]

    patient   = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                  related_name="medical_history")
    type      = models.CharField(max_length=20, choices=TYPES)
    condition = models.CharField(max_length=150)
    relation  = models.CharField(max_length=50, blank=True)
    year      = models.IntegerField(null=True, blank=True)
    notes     = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "patient_medical_history"
