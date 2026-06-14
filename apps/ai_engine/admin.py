from django.contrib import admin
from .models import AISymptomSession, AIDiagnosis, MedicalImage, AIImageAnalysis


class DiagnosisInline(admin.TabularInline):
    model       = AIDiagnosis
    extra       = 0
    readonly_fields = ["disease_name", "probability", "rank"]


@admin.register(AISymptomSession)
class AISymptomSessionAdmin(admin.ModelAdmin):
    list_display  = ["patient", "severity_level", "created_at"]
    list_filter   = ["severity_level"]
    search_fields = ["patient__first_name", "symptoms_text"]
    readonly_fields = ["ai_raw_output", "created_at"]
    inlines       = [DiagnosisInline]


@admin.register(MedicalImage)
class MedicalImageAdmin(admin.ModelAdmin):
    list_display  = ["patient", "image_type", "created_at"]
    list_filter   = ["image_type"]
    search_fields = ["patient__first_name"]


@admin.register(AIImageAnalysis)
class AIImageAnalysisAdmin(admin.ModelAdmin):
    list_display    = ["image", "analysis_type", "result_label", "confidence_score", "created_at"]
    list_filter     = ["analysis_type"]
    readonly_fields = ["result_details", "created_at"]
