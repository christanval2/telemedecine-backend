from datetime import date
from rest_framework import serializers
from django.utils import timezone
from .models import Appointment, Consultation, ConsultationMessage, DoctorReview
from apps.patients.serializers import PatientProfileSerializer
from apps.doctors.serializers import DoctorListSerializer


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    doctor_name  = serializers.CharField(source="doctor.full_name",  read_only=True)
    status_label = serializers.CharField(source="get_status_display", read_only=True)
    type_label   = serializers.CharField(source="get_type_display",   read_only=True)
    consultation_id = serializers.IntegerField(source="consultation.id", read_only=True)

    class Meta:
        model  = Appointment
        fields = [
            "id","patient","patient_name","doctor","doctor_name",
            "appointment_date","start_time","end_time","type","type_label",
            "status","status_label","reason","cancellation_reason",
            "cancelled_by","consultation_id","created_at",
        ]
        read_only_fields = ["id","patient","created_at"]

    def validate_status(self, value):
        allowed = ["pending", "confirmed", "completed", "cancelled", "no_show"]
        if value not in allowed:
            raise serializers.ValidationError("Statut invalide.")
        return value


class AppointmentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Appointment
        fields = ["id","doctor","appointment_date","start_time","type","reason","status"]
        read_only_fields = ["id","status"]

    def validate_appointment_date(self, value):
        if value < timezone.now().date():
            raise serializers.ValidationError("La date ne peut pas être dans le passé.")
        return value

    def create(self, validated_data):
        patient = self.context["request"].user.patient_profile
        appointment = Appointment.objects.create(patient=patient, status="pending", **validated_data)
        from apps.notifications.tasks import notify_appointment_created
        notify_appointment_created(appointment.id)
        return appointment


class ConsultationMessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source="sender.id", read_only=True)

    class Meta:
        model  = ConsultationMessage
        fields = ["id","sender","sender_name","message_type","content","file","file_name","is_read","sent_at"]
        read_only_fields = ["id","sender","sent_at"]


class ConsultationSerializer(serializers.ModelSerializer):
    messages     = ConsultationMessageSerializer(many=True, read_only=True)
    patient_name = serializers.CharField(source="patient.full_name", read_only=True)
    doctor_name  = serializers.CharField(source="doctor.full_name",  read_only=True)
    follow_up_date = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    class Meta:
        model  = Consultation
        fields = [
            "id","appointment","patient","patient_name","doctor","doctor_name",
            "started_at","ended_at","duration_minutes","chief_complaint",
            "symptoms_noted","physical_exam","diagnosis","treatment_plan",
            "doctor_notes","follow_up_needed","follow_up_date","status","messages","created_at",
        ]
        read_only_fields = ["id","patient","doctor","created_at"]

    def validate_follow_up_date(self, value):
        if value in (None, ""):
            return None
        try:
            return date.fromisoformat(value)
        except ValueError:
            raise serializers.ValidationError("La date doit être au format YYYY-MM-DD.")


class DoctorReviewSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()

    class Meta:
        model  = DoctorReview
        fields = ["id","consultation","patient_name","doctor","rating","comment","is_anonymous","created_at"]
        read_only_fields = ["id","patient","doctor","created_at"]

    def get_patient_name(self, obj):
        if obj.is_anonymous:
            return "Anonyme"
        return obj.patient.full_name

    def create(self, validated_data):
        patient   = self.context["request"].user.patient_profile
        consult   = validated_data.pop("consultation")
        doctor    = consult.doctor
        return DoctorReview.objects.create(patient=patient, doctor=doctor, consultation=consult, **validated_data)
