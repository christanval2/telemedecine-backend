"""Vues génériques de base CamerDoc."""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone


class HealthCheckView(APIView):
    """Endpoint de santé pour les load balancers."""
    permission_classes = []

    def get(self, request):
        return Response({
            "status":  "ok",
            "service": "CamerDoc API",
            "time":    timezone.now().isoformat(),
        })
