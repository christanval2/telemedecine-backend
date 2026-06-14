from rest_framework import generics, filters, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend
from .models import DoctorProfile, DoctorAvailability, Specialty
from .serializers import (DoctorProfileSerializer, DoctorListSerializer,
                           DoctorAvailabilitySerializer, SpecialtySerializer)
from .filters import DoctorFilter
from apps.users.permissions import IsDoctor


class SpecialtyListView(generics.ListAPIView):
    queryset           = Specialty.objects.all()
    serializer_class   = SpecialtySerializer
    permission_classes = [AllowAny]


class DoctorListView(generics.ListAPIView):
    serializer_class   = DoctorListSerializer
    permission_classes = [AllowAny]
    filter_backends    = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class    = DoctorFilter
    search_fields      = ["first_name","last_name","hospital_name","city"]
    ordering_fields    = ["consultation_fee","average_rating","years_experience"]
    ordering           = ["-average_rating"]

    def get_queryset(self):
        return DoctorProfile.objects.filter(is_verified=True).select_related("specialty")


class DoctorDetailView(generics.RetrieveAPIView):
    serializer_class   = DoctorProfileSerializer
    permission_classes = [AllowAny]
    queryset           = DoctorProfile.objects.filter(is_verified=True)


class MyDoctorProfileView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated, IsDoctor]
    parser_classes     = [MultiPartParser, FormParser]

    def get_serializer_class(self):
        return DoctorProfileSerializer

    def get_object(self):
        return DoctorProfile.objects.get(user=self.request.user)


class DoctorAvailabilityView(generics.ListCreateAPIView):
    serializer_class   = DoctorAvailabilitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        doctor_id = self.kwargs.get("doctor_id")
        if doctor_id:
            return DoctorAvailability.objects.filter(doctor_id=doctor_id, is_active=True)
        return DoctorAvailability.objects.filter(doctor__user=self.request.user)

    def perform_create(self, serializer):
        doctor = DoctorProfile.objects.get(user=self.request.user)
        serializer.save(doctor=doctor)


class DoctorAvailabilityDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class   = DoctorAvailabilitySerializer
    permission_classes = [IsAuthenticated, IsDoctor]

    def get_queryset(self):
        return DoctorAvailability.objects.filter(doctor__user=self.request.user)


class ToggleAvailabilityView(APIView):
    permission_classes = [IsAuthenticated, IsDoctor]

    def post(self, request):
        profile = DoctorProfile.objects.get(user=request.user)
        profile.is_available = not profile.is_available
        profile.save()
        return Response({"is_available": profile.is_available})
