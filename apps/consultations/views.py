from rest_framework import generics, status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import Appointment, Consultation, ConsultationMessage, DoctorReview
from .serializers import (AppointmentSerializer, AppointmentCreateSerializer,
                           ConsultationSerializer, ConsultationMessageSerializer,
                           DoctorReviewSerializer)
from apps.users.permissions import IsPatient, IsDoctor


class AppointmentCreateView(generics.CreateAPIView):
    serializer_class   = AppointmentCreateSerializer
    permission_classes = [IsAuthenticated, IsPatient]


class AppointmentListView(generics.ListAPIView):
    serializer_class   = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends    = [filters.OrderingFilter]
    ordering           = ["-appointment_date"]

    def get_queryset(self):
        user = self.request.user
        if user.is_patient:
            return Appointment.objects.filter(patient__user=user)
        if user.is_doctor:
            return Appointment.objects.filter(doctor__user=user)
        return Appointment.objects.none()


class AppointmentDetailView(generics.RetrieveUpdateAPIView):
    serializer_class   = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_patient:
            return Appointment.objects.filter(patient__user=user)
        return Appointment.objects.filter(doctor__user=user)


class CancelAppointmentView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        appt = get_object_or_404(Appointment, pk=pk)
        role = "patient" if request.user.is_patient else "doctor"
        appt.status             = "cancelled"
        appt.cancelled_by       = role
        appt.cancellation_reason = request.data.get("reason","")
        appt.save()
        # Notification à l'autre partie
        from apps.notifications.tasks import notify_appointment_cancelled
        notify_appointment_cancelled(appt.id, role)
        return Response({"message": "Rendez-vous annulé."})


class ConsultationStartView(APIView):
    """Démarre la consultation (crée l'objet Consultation)"""
    permission_classes = [IsAuthenticated, IsDoctor]

    def post(self, request, appt_id):
        appt = get_object_or_404(Appointment, pk=appt_id, doctor__user=request.user)
        if hasattr(appt, "consultation"):
            return Response({"error": "Consultation déjà démarrée."}, status=400)
        consultation = Consultation.objects.create(
            appointment=appt,
            patient=appt.patient,
            doctor=appt.doctor,
            started_at=timezone.now(),
            status="in_progress",
        )
        appt.status = "completed"
        appt.save()
        from apps.notifications.tasks import notify_consultation_started
        notify_consultation_started(consultation.id)
        return Response(ConsultationSerializer(consultation).data, status=201)


class ConsultationDetailView(generics.RetrieveUpdateAPIView):
    serializer_class   = ConsultationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_patient:
            return Consultation.objects.filter(patient__user=user)
        return Consultation.objects.filter(doctor__user=user)


class ConsultationEndView(APIView):
    permission_classes = [IsAuthenticated, IsDoctor]

    def post(self, request, pk):
        consultation = get_object_or_404(Consultation, pk=pk, doctor__user=request.user)
        consultation.ended_at = timezone.now()
        if consultation.started_at:
            delta = consultation.ended_at - consultation.started_at
            consultation.duration_minutes = int(delta.total_seconds() / 60)
        consultation.status = "completed"
        consultation.save()
        from apps.notifications.tasks import notify_consultation_ended
        notify_consultation_ended(consultation.id)
        return Response(ConsultationSerializer(consultation).data)


class ConsultationHistoryView(generics.ListAPIView):
    serializer_class   = ConsultationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Consultation.objects.filter(status="completed")
        if user.is_patient:
            return qs.filter(patient__user=user).order_by("-created_at")
        return qs.filter(doctor__user=user).order_by("-created_at")


class SendMessageView(generics.CreateAPIView):
    serializer_class   = ConsultationMessageSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        consultation = get_object_or_404(Consultation, pk=self.kwargs["pk"])
        message = serializer.save(sender=self.request.user, consultation=consultation)
        self.notify_other(message)

    def notify_other(self, message):
        consultation = message.consultation
        other_user = (
            consultation.patient.user
            if message.sender == consultation.doctor.user
            else consultation.doctor.user
        )
        from apps.notifications.services import NotificationService
        NotificationService().send_push(
            user=other_user,
            title="Nouveau message de consultation",
            body=message.content[:120] or "Un nouveau message a été envoyé.",
            data={"type": "new_message", "consultation_id": consultation.id},
        )


class DoctorReviewCreateView(generics.CreateAPIView):
    serializer_class   = DoctorReviewSerializer
    permission_classes = [IsAuthenticated, IsPatient]


class DoctorReviewListView(generics.ListAPIView):
    serializer_class   = DoctorReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DoctorReview.objects.filter(
            doctor_id=self.kwargs["doctor_id"], is_reported=False
        ).order_by("-created_at")
