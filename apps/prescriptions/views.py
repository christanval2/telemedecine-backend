from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import Prescription, Medication, MedicationReminder, MedicationIntakeLog
from .serializers import (PrescriptionSerializer, MedicationSerializer,
                           MedicationReminderSerializer, MedicationIntakeLogSerializer)
from apps.users.permissions import IsPatient, IsDoctor


class MedicationListView(generics.ListAPIView):
    serializer_class = MedicationSerializer
    queryset         = Medication.objects.all()
    search_fields    = ["name_commercial","name_generic","category"]


class PrescriptionCreateView(generics.CreateAPIView):
    serializer_class   = PrescriptionSerializer
    permission_classes = [IsAuthenticated, IsDoctor]

    def perform_create(self, serializer):
        doctor = self.request.user.doctor_profile
        prescription = serializer.save(doctor=doctor)
        from apps.notifications.tasks import notify_prescription_created
        notify_prescription_created(prescription.id)


class PrescriptionListView(generics.ListAPIView):
    serializer_class   = PrescriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_patient:
            return Prescription.objects.filter(patient__user=user).order_by("-issued_at")
        if user.is_doctor:
            return Prescription.objects.filter(doctor__user=user).order_by("-issued_at")
        return Prescription.objects.none()


class PrescriptionDetailView(generics.RetrieveAPIView):
    serializer_class   = PrescriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_patient:
            return Prescription.objects.filter(patient__user=user)
        return Prescription.objects.filter(doctor__user=user)


class ReminderListCreateView(generics.ListCreateAPIView):
    serializer_class   = MedicationReminderSerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def get_queryset(self):
        return MedicationReminder.objects.filter(
            patient__user=self.request.user, is_active=True)

    def perform_create(self, serializer):
        patient = self.request.user.patient_profile
        serializer.save(patient=patient)


class ReminderDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class   = MedicationReminderSerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def get_queryset(self):
        return MedicationReminder.objects.filter(patient__user=self.request.user)


class MarkMedicineTakenView(APIView):
    permission_classes = [IsAuthenticated, IsPatient]

    def post(self, request, log_id):
        log = get_object_or_404(MedicationIntakeLog, pk=log_id,
                                reminder__patient__user=request.user)
        log.status   = "taken"
        log.taken_at = timezone.now()
        log.save()
        return Response({"message": "Médicament marqué comme pris."})


class IntakeLogListView(generics.ListAPIView):
    serializer_class   = MedicationIntakeLogSerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def get_queryset(self):
        return MedicationIntakeLog.objects.filter(
            reminder__patient__user=self.request.user).order_by("-scheduled_at")[:50]
