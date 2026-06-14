from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Notification, PushToken, EpidemicAlert
from .serializers import NotificationSerializer, PushTokenSerializer, EpidemicAlertSerializer
from .services import NotificationService

svc = NotificationService()


class NotificationListView(generics.ListAPIView):
    serializer_class   = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


class UnreadCountView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        count = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response({"unread_count": count})


class MarkReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        Notification.objects.filter(pk=pk, user=request.user).update(is_read=True)
        return Response({"message": "Notification lue."})


class MarkAllReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        svc.mark_all_read(request.user)
        return Response({"message": "Toutes les notifications lues."})


class RegisterPushTokenView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        token    = request.data.get("token")
        platform = request.data.get("platform","android")
        if not token:
            return Response({"error": "Token requis."}, status=400)
        PushToken.objects.update_or_create(
            user=request.user, token=token,
            defaults={"platform": platform, "is_active": True}
        )
        return Response({"message": "Token enregistré."})


class EpidemicAlertListView(generics.ListAPIView):
    serializer_class   = EpidemicAlertSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return EpidemicAlert.objects.filter(is_active=True)
