from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from .models import PatientProfile, PatientAllergy, PatientChronicDisease, PatientMedicalHistory
from .serializers import (
    PatientProfileSerializer, PatientProfileUpdateSerializer,
    PatientAllergySerializer, PatientChronicDiseaseSerializer,
    PatientMedicalHistorySerializer,
)
from apps.users.permissions import IsPatient


class MyProfileView(generics.RetrieveUpdateAPIView):
    """GET/PUT profil du patient connecté"""
    permission_classes = [IsAuthenticated, IsPatient]
    parser_classes     = [MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.request.method in ("PUT","PATCH"):
            return PatientProfileUpdateSerializer
        return PatientProfileSerializer

    def get_object(self):
        return PatientProfile.objects.get(user=self.request.user)


class PatientAllergyListCreateView(generics.ListCreateAPIView):
    serializer_class   = PatientAllergySerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def get_queryset(self):
        return PatientAllergy.objects.filter(patient__user=self.request.user)

    def perform_create(self, serializer):
        patient = PatientProfile.objects.get(user=self.request.user)
        serializer.save(patient=patient)


class PatientAllergyDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class   = PatientAllergySerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def get_queryset(self):
        return PatientAllergy.objects.filter(patient__user=self.request.user)


class ChronicDiseaseListCreateView(generics.ListCreateAPIView):
    serializer_class   = PatientChronicDiseaseSerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def get_queryset(self):
        return PatientChronicDisease.objects.filter(patient__user=self.request.user)

    def perform_create(self, serializer):
        patient = PatientProfile.objects.get(user=self.request.user)
        serializer.save(patient=patient)


class MedicalHistoryListCreateView(generics.ListCreateAPIView):
    serializer_class   = PatientMedicalHistorySerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def get_queryset(self):
        return PatientMedicalHistory.objects.filter(patient__user=self.request.user)

    def perform_create(self, serializer):
        patient = PatientProfile.objects.get(user=self.request.user)
        serializer.save(patient=patient)


class PatientDetailView(generics.RetrieveAPIView):
    """Accès médecin au profil d'un patient (lecture seule)"""
    serializer_class   = PatientProfileSerializer
    permission_classes = [IsAuthenticated]
    queryset           = PatientProfile.objects.all()
