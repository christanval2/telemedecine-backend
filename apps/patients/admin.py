from django.contrib import admin
from .models import PatientProfile, PatientAllergy, PatientChronicDisease, PatientMedicalHistory


class AllergyInline(admin.TabularInline):
    model = PatientAllergy
    extra = 0

class ChronicInline(admin.TabularInline):
    model = PatientChronicDisease
    extra = 0

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display  = ["full_name","city","blood_type","created_at"]
    search_fields = ["first_name","last_name","user__phone"]
    inlines       = [AllergyInline, ChronicInline]
