from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from .models import VitalSign, Vaccination, Surgery, Hospitalization
from .serializers import (VitalSignSerializer, VaccinationSerializer,
                           SurgerySerializer, HospitalizationSerializer)
from apps.users.permissions import IsPatient
from apps.patients.models import PatientProfile


class VitalSignListCreateView(generics.ListCreateAPIView):
    serializer_class   = VitalSignSerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def get_queryset(self):
        return VitalSign.objects.filter(patient__user=self.request.user)

    def perform_create(self, serializer):
        patient = PatientProfile.objects.get(user=self.request.user)
        serializer.save(patient=patient, recorded_by=self.request.user)


class VaccinationListCreateView(generics.ListCreateAPIView):
    serializer_class   = VaccinationSerializer
    permission_classes = [IsAuthenticated, IsPatient]
    parser_classes     = [MultiPartParser, FormParser]

    def get_queryset(self):
        return Vaccination.objects.filter(patient__user=self.request.user)

    def perform_create(self, serializer):
        patient = PatientProfile.objects.get(user=self.request.user)
        serializer.save(patient=patient)


class SurgeryListCreateView(generics.ListCreateAPIView):
    serializer_class   = SurgerySerializer
    permission_classes = [IsAuthenticated, IsPatient]
    parser_classes     = [MultiPartParser, FormParser]

    def get_queryset(self):
        return Surgery.objects.filter(patient__user=self.request.user)

    def perform_create(self, serializer):
        patient = PatientProfile.objects.get(user=self.request.user)
        serializer.save(patient=patient)


class HospitalizationListCreateView(generics.ListCreateAPIView):
    serializer_class   = HospitalizationSerializer
    permission_classes = [IsAuthenticated, IsPatient]
    parser_classes     = [MultiPartParser, FormParser]

    def get_queryset(self):
        return Hospitalization.objects.filter(patient__user=self.request.user)

    def perform_create(self, serializer):
        patient = PatientProfile.objects.get(user=self.request.user)
        serializer.save(patient=patient)
