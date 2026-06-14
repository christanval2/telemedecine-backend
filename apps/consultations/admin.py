from django.contrib import admin
from .models import Appointment, Consultation, ConsultationMessage, DoctorReview


class MessageInline(admin.TabularInline):
    model  = ConsultationMessage
    extra  = 0
    fields = ["sender", "message_type", "content", "sent_at"]
    readonly_fields = ["sent_at"]


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display  = ["patient", "doctor", "appointment_date", "start_time", "type", "status"]
    list_filter   = ["status", "type", "appointment_date"]
    search_fields = ["patient__first_name", "patient__last_name",
                     "doctor__first_name", "doctor__last_name"]
    ordering      = ["-appointment_date"]


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display  = ["patient", "doctor", "status", "duration_minutes", "created_at"]
    list_filter   = ["status"]
    search_fields = ["patient__first_name", "doctor__first_name"]
    inlines       = [MessageInline]
    readonly_fields = ["started_at", "ended_at", "duration_minutes"]


@admin.register(DoctorReview)
class DoctorReviewAdmin(admin.ModelAdmin):
    list_display  = ["patient", "doctor", "rating", "is_reported", "created_at"]
    list_filter   = ["rating", "is_reported"]
    actions       = ["mark_reported", "clear_reported"]

    def mark_reported(self, request, qs):
        qs.update(is_reported=True)
    mark_reported.short_description = "Marquer comme signalé"

    def clear_reported(self, request, qs):
        qs.update(is_reported=False)
    clear_reported.short_description = "Effacer le signalement"
