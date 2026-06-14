"""
CamerDoc - Vues IA
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from .services import AIService
from .serializers import (
    SymptomInputSerializer, SymptomResultSerializer,
    ImageAnalysisSerializer, ImageResultSerializer,
)
from apps.patients.models import PatientProfile
import logging

logger = logging.getLogger(__name__)
_ai_service = None

def get_ai_service():
    global _ai_service
    if _ai_service is None:
        _ai_service = AIService()
    return _ai_service


class SymptomCheckView(APIView):
    """Analyse des symptômes par IA"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SymptomInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        patient = PatientProfile.objects.get(user=request.user)
        result = get_ai_service().analyze_symptoms(
            patient=patient,
            symptoms_text=serializer.validated_data['symptoms_text'],
            context=serializer.validated_data.get('context', {}),
        )
        return Response(SymptomResultSerializer(result).data)


class MalariaDetectionView(APIView):
    """Détection du paludisme sur image de lame"""
    permission_classes = [IsAuthenticated]
    parser_classes     = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = ImageAnalysisSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        image_file = serializer.validated_data['image']
        patient    = PatientProfile.objects.get(user=request.user)
        result = get_ai_service().detect_malaria(patient=patient, image_file=image_file)
        return Response(ImageResultSerializer(result).data)


class SkinAnalysisView(APIView):
    """Analyse dermatologique par IA"""
    permission_classes = [IsAuthenticated]
    parser_classes     = [MultiPartParser, FormParser]

    def post(self, request):
        image_file = request.FILES.get('image')
        if not image_file:
            return Response({'error': 'Image requise.'}, status=status.HTTP_400_BAD_REQUEST)
        patient = PatientProfile.objects.get(user=request.user)
        result  = get_ai_service().analyze_skin(patient=patient, image_file=image_file)
        return Response(result)


class OCRPrescriptionView(APIView):
    """OCR d'ordonnance manuscrite"""
    permission_classes = [IsAuthenticated]
    parser_classes     = [MultiPartParser, FormParser]

    def post(self, request):
        image_file = request.FILES.get('image')
        if not image_file:
            return Response({'error': 'Image requise.'}, status=status.HTTP_400_BAD_REQUEST)
        patient = PatientProfile.objects.get(user=request.user)
        result  = get_ai_service().ocr_prescription(patient=patient, image_file=image_file)
        return Response(result)


class LabResultAnalysisView(APIView):
    """Analyse de résultats de laboratoire"""
    permission_classes = [IsAuthenticated]
    parser_classes     = [MultiPartParser, FormParser]

    def post(self, request):
        image_file = request.FILES.get('image')
        if not image_file:
            return Response({'error': 'Image ou PDF requis.'}, status=status.HTTP_400_BAD_REQUEST)
        patient = PatientProfile.objects.get(user=request.user)
        result  = get_ai_service().analyze_lab_result(patient=patient, image_file=image_file)
        return Response(result)


class DiagnosisHistoryView(APIView):
    """Historique des diagnostics IA du patient"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from .models import AISymptomSession
        patient  = PatientProfile.objects.get(user=request.user)
        sessions = AISymptomSession.objects.filter(patient=patient).order_by('-created_at')[:20]
        from .serializers import SessionHistorySerializer
        return Response(SessionHistorySerializer(sessions, many=True).data)
