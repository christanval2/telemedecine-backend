from django.db import models
from apps.patients.models import PatientProfile
from apps.users.models import User


class AISymptomSession(models.Model):
    patient             = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                             related_name="ai_sessions")
    symptoms_text       = models.TextField()
    symptoms_structured = models.JSONField(default=dict, blank=True)
    duration_days       = models.IntegerField(null=True, blank=True)
    severity_level      = models.CharField(max_length=20, blank=True)
    context_data        = models.JSONField(default=dict, blank=True)
    ai_raw_output       = models.JSONField(default=dict, blank=True)
    created_at          = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_symptom_sessions"
        ordering = ["-created_at"]


class AIDiagnosis(models.Model):
    session      = models.ForeignKey(AISymptomSession, on_delete=models.CASCADE,
                                      related_name="diagnoses")
    disease_name = models.CharField(max_length=100)
    probability  = models.DecimalField(max_digits=5, decimal_places=4)
    rank         = models.IntegerField()
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_diagnoses"
        ordering = ["rank"]


class AIRecommendation(models.Model):
    session        = models.OneToOneField(AISymptomSession, on_delete=models.CASCADE,
                                           related_name="recommendation")
    urgency_level  = models.CharField(max_length=20)
    recommendation = models.CharField(max_length=30)
    advice_text    = models.TextField(blank=True)
    first_aid_tips = models.TextField(blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_recommendations"


class MedicalImage(models.Model):
    IMAGE_TYPES = [
        ("malaria_slide","Lame paludisme"),("skin","Dermatologie"),
        ("prescription","Ordonnance"),("lab_result","Résultat labo"),
        ("xray","Radiographie"),("echo","Échographie"),
    ]
    patient     = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                     related_name="medical_images")
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    image_type  = models.CharField(max_length=30, choices=IMAGE_TYPES)
    image       = models.ImageField(upload_to="medical_images/")
    original_name = models.CharField(max_length=100, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "medical_images"


class AIImageAnalysis(models.Model):
    image            = models.OneToOneField(MedicalImage, on_delete=models.CASCADE,
                                             related_name="analysis")
    analysis_type    = models.CharField(max_length=30)
    result_label     = models.CharField(max_length=100, blank=True)
    confidence_score = models.DecimalField(max_digits=5, decimal_places=4, null=True)
    result_details   = models.JSONField(default=dict)
    recommendation   = models.TextField(blank=True)
    model_version    = models.CharField(max_length=20, blank=True)
    processing_time_ms = models.IntegerField(null=True)
    created_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_image_analyses"
