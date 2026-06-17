"""
CamerDoc — Vues Administration
Accessible uniquement aux administrateurs.
"""
from rest_framework import generics, status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, Sum, Q
from .models import AdminAction, SystemLog, AppSetting
from .serializers import (
    AdminActionSerializer, SystemLogSerializer, AppSettingSerializer,
    UserAdminSerializer, RoleAdminSerializer, DashboardStatsSerializer,
)
from apps.users.models import User, Role
from apps.users.permissions import IsAdminUser


# ─── Dashboard ────────────────────────────────────────────────────────────────

class DashboardView(APIView):
    """Statistiques générales de la plateforme."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        from apps.patients.models import PatientProfile
        from apps.doctors.models import DoctorProfile
        from apps.pharmacists.models import PharmacistProfile
        from apps.consultations.models import Consultation
        from apps.prescriptions.models import Prescription
        from apps.payments.models import Transaction
        from apps.ai_engine.models import AIDiagnosis

        today     = timezone.now().date()
        week_ago  = timezone.now() - timedelta(days=7)

        # Top 5 maladies diagnostiquées par l'IA
        top_diseases = list(
            AIDiagnosis.objects.values("disease_name")
            .annotate(count=Count("id"))
            .order_by("-count")[:5]
        )

        stats = {
            "total_patients":      PatientProfile.objects.count(),
            "total_doctors":       DoctorProfile.objects.count(),
            "total_pharmacists":   PharmacistProfile.objects.count(),
            "total_consultations": Consultation.objects.count(),
            "consultations_today": Consultation.objects.filter(
                                       created_at__date=today).count(),
            "total_prescriptions": Prescription.objects.count(),
            "total_transactions":  Transaction.objects.filter(status="success").count(),
            "revenue_total_xaf":   Transaction.objects.filter(
                                       status="success").aggregate(
                                       Sum("amount"))["amount__sum"] or 0,
            "top_diseases":        top_diseases,
            "new_users_this_week": User.objects.filter(
                                       created_at__gte=week_ago).count(),
        }
        return Response(DashboardStatsSerializer(stats).data)


# ─── Gestion utilisateurs ─────────────────────────────────────────────────────

class RoleListView(generics.ListAPIView):
    """Liste des rôles avec le nombre d'utilisateurs."""
    serializer_class   = RoleAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset           = Role.objects.all()


class UserListView(generics.ListAPIView):
    """Liste de tous les utilisateurs."""
    serializer_class   = UserAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filter_backends    = [filters.SearchFilter, filters.OrderingFilter]
    search_fields      = ["phone","email"]
    ordering_fields    = ["created_at","last_login"]
    ordering           = ["-created_at"]

    def get_queryset(self):
        qs       = User.objects.select_related("role")
        role     = self.request.query_params.get("role")
        is_active = self.request.query_params.get("is_active")
        if role:
            qs = qs.filter(role__name=role)
        if is_active is not None:
            qs = qs.filter(is_active=is_active == "true")
        return qs


class UserDetailAdminView(generics.RetrieveAPIView):
    serializer_class   = UserAdminSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset           = User.objects.all()


class ToggleUserBlockView(APIView):
    """Bloquer / débloquer un utilisateur."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk):
        user = User.objects.get(pk=pk)
        if user == request.user:
            return Response({"error": "Impossible de se bloquer soi-même."},
                            status=400)
        user.is_blocked = not user.is_blocked
        user.save(update_fields=["is_blocked"])
        AdminAction.objects.create(
            admin=request.user,
            action="block_user" if user.is_blocked else "unblock_user",
            target_type="user",
            target_id=user.id,
        )
        state = "bloqué" if user.is_blocked else "débloqué"
        return Response({"message": f"Utilisateur {state}.",
                         "is_blocked": user.is_blocked})


class VerifyDoctorView(APIView):
    """Valider le compte d'un médecin."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk):
        from apps.doctors.models import DoctorProfile
        doctor = DoctorProfile.objects.get(user_id=pk)
        doctor.is_verified      = True
        doctor.user.is_verified = True
        doctor.user.save(update_fields=["is_verified"])
        doctor.save(update_fields=["is_verified"])
        AdminAction.objects.create(
            admin=request.user,
            action="verify_doctor",
            target_type="doctor",
            target_id=pk,
        )
        # Notifier le médecin
        from apps.notifications.services import NotificationService
        NotificationService().send_push(
            user=doctor.user,
            title="Compte vérifié ✅",
            body="Votre compte médecin a été validé. Vous pouvez maintenant recevoir des patients.",
            data={"type": "account_verified"},
        )
        return Response({"message": "Médecin vérifié avec succès."})


# ─── Modération des avis ──────────────────────────────────────────────────────

class ReportedReviewListView(generics.ListAPIView):
    """Avis signalés par les utilisateurs."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        from apps.consultations.models import DoctorReview
        from apps.consultations.serializers import DoctorReviewSerializer
        reviews = DoctorReview.objects.filter(is_reported=True).order_by("-created_at")
        return Response(DoctorReviewSerializer(reviews, many=True).data)


class DeleteReviewView(APIView):
    """Supprimer un avis abusif."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def delete(self, request, pk):
        from apps.consultations.models import DoctorReview
        review = DoctorReview.objects.get(pk=pk)
        review.delete()
        AdminAction.objects.create(
            admin=request.user, action="delete_review",
            target_type="review", target_id=pk,
        )
        return Response({"message": "Avis supprimé."}, status=204)


# ─── Alertes épidémiques ──────────────────────────────────────────────────────

class CreateEpidemicAlertView(APIView):
    """Créer et diffuser une alerte épidémique."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request):
        from apps.notifications.models import EpidemicAlert
        from apps.notifications.serializers import EpidemicAlertSerializer
        from apps.notifications.services import NotificationService

        serializer = EpidemicAlertSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        alert = EpidemicAlert.objects.create(
            **serializer.validated_data,
            created_by=request.user,
        )
        # Notifier tous les utilisateurs actifs
        users = User.objects.filter(is_active=True)
        NotificationService().send_bulk_push(
            users=users,
            title=f"⚠️ Alerte {alert.severity.upper()} — {alert.disease}",
            body=alert.message,
            data={"type": "epidemic_alert", "alert_id": alert.id},
        )
        AdminAction.objects.create(
            admin=request.user, action="create_epidemic_alert",
            target_type="epidemic_alert", target_id=alert.id,
        )
        return Response(EpidemicAlertSerializer(alert).data, status=201)


class CloseEpidemicAlertView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk):
        from apps.notifications.models import EpidemicAlert
        alert           = EpidemicAlert.objects.get(pk=pk)
        alert.is_active = False
        alert.ends_at   = timezone.now()
        alert.save()
        return Response({"message": "Alerte fermée."})


# ─── Paramètres & Logs ────────────────────────────────────────────────────────

class AppSettingListView(generics.ListCreateAPIView):
    serializer_class   = AppSettingSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset           = AppSetting.objects.all()

    def perform_create(self, serializer):
        serializer.save(updated_by=self.request.user)


class AppSettingDetailView(generics.RetrieveUpdateAPIView):
    serializer_class   = AppSettingSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset           = AppSetting.objects.all()

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


class SystemLogListView(generics.ListAPIView):
    serializer_class   = SystemLogSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    filter_backends    = [filters.OrderingFilter]
    ordering           = ["-created_at"]

    def get_queryset(self):
        qs    = SystemLog.objects.all()
        level = self.request.query_params.get("level")
        svc   = self.request.query_params.get("service")
        if level:
            qs = qs.filter(level=level)
        if svc:
            qs = qs.filter(service__icontains=svc)
        return qs


class AdminActionLogView(generics.ListAPIView):
    serializer_class   = AdminActionSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]
    queryset           = AdminAction.objects.select_related("admin")


# ─── Statistiques avancées ────────────────────────────────────────────────────

class ConsultationStatsView(APIView):
    """Évolution des consultations sur 30 jours."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        from apps.consultations.models import Consultation
        from django.db.models.functions import TruncDate
        data = (
            Consultation.objects
            .filter(created_at__gte=timezone.now() - timedelta(days=30))
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(count=Count("id"))
            .order_by("date")
        )
        return Response(list(data))


class RevenueStatsView(APIView):
    """Revenus journaliers sur 30 jours."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        from apps.payments.models import Transaction
        from django.db.models.functions import TruncDate
        data = (
            Transaction.objects
            .filter(
                status="success",
                created_at__gte=timezone.now() - timedelta(days=30)
            )
            .annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("date")
        )
        return Response(list(data))


class TopDoctorsView(APIView):
    """Médecins les plus actifs (par nombre de consultations)."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        from apps.consultations.models import Consultation
        data = (
            Consultation.objects
            .values("doctor__id","doctor__first_name","doctor__last_name",
                    "doctor__specialty__name")
            .annotate(total=Count("id"))
            .order_by("-total")[:10]
        )
        return Response(list(data))


class UserGrowthView(APIView):
    """Croissance des inscriptions sur 30 jours."""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        from django.db.models.functions import TruncDate
        data = (
            User.objects
            .filter(created_at__gte=timezone.now() - timedelta(days=30))
            .annotate(date=TruncDate("created_at"))
            .values("date","role__name")
            .annotate(count=Count("id"))
            .order_by("date")
        )
        return Response(list(data))
