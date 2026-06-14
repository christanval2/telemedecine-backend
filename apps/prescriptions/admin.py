from django.contrib import admin
from .models import Medication, Prescription, PrescriptionItem, MedicationReminder


class PrescriptionItemInline(admin.TabularInline):
    model  = PrescriptionItem
    extra  = 0


@admin.register(Medication)
class MedicationAdmin(admin.ModelAdmin):
    list_display  = ["name_commercial", "name_generic", "category",
                     "requires_prescription"]
    list_filter   = ["category", "requires_prescription"]
    search_fields = ["name_commercial", "name_generic"]


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display    = ["prescription_number", "patient", "doctor",
                       "status", "issued_at", "valid_until"]
    list_filter     = ["status"]
    search_fields   = ["prescription_number", "patient__first_name",
                       "doctor__first_name"]
    readonly_fields = ["prescription_number", "qr_code_url", "issued_at"]
    inlines         = [PrescriptionItemInline]


@admin.register(MedicationReminder)
class MedicationReminderAdmin(admin.ModelAdmin):
    list_display  = ["patient", "medication_name", "reminder_time",
                     "start_date", "is_active"]
    list_filter   = ["is_active"]
    search_fields = ["patient__first_name", "medication_name"]
