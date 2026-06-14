from django.contrib import admin
from .models import VitalSign, Vaccination, Surgery, Hospitalization


@admin.register(VitalSign)
class VitalSignAdmin(admin.ModelAdmin):
    list_display = ["patient", "systolic_bp", "diastolic_bp",
                    "heart_rate", "temperature", "recorded_at"]
    list_filter  = ["recorded_at"]
    search_fields = ["patient__first_name", "patient__last_name"]


@admin.register(Vaccination)
class VaccinationAdmin(admin.ModelAdmin):
    list_display  = ["patient", "vaccine_name", "administered_at", "next_dose_date"]
    search_fields = ["patient__first_name", "vaccine_name"]


@admin.register(Surgery)
class SurgeryAdmin(admin.ModelAdmin):
    list_display  = ["patient", "surgery_name", "surgery_date", "hospital"]
    search_fields = ["patient__first_name", "surgery_name"]


@admin.register(Hospitalization)
class HospitalizationAdmin(admin.ModelAdmin):
    list_display  = ["patient", "hospital_name", "admission_date", "discharge_date"]
    search_fields = ["patient__first_name", "hospital_name"]
