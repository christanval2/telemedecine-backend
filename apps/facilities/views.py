from rest_framework import generics, filters
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import HealthFacility
from .serializers import HealthFacilitySerializer
from .filters import FacilityFilter


class FacilityListView(generics.ListAPIView):
    """
    Liste des établissements de santé.
    Supporte filtres : city, type, has_emergency, is_open_24h
    Supporte coordonnées GPS : ?lat=3.848&lng=11.502 pour distance
    """
    serializer_class   = HealthFacilitySerializer
    permission_classes = [AllowAny]
    filter_backends    = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class    = FacilityFilter
    search_fields      = ["name","city","address"]
    ordering_fields    = ["name","city"]
    ordering           = ["city","name"]

    def get_queryset(self):
        return HealthFacility.objects.filter(
            is_active=True
        ).prefetch_related("hours","specialties__specialty")

    def get_serializer_context(self):
        return {"request": self.request}


class FacilityDetailView(generics.RetrieveAPIView):
    serializer_class   = HealthFacilitySerializer
    permission_classes = [AllowAny]
    queryset           = HealthFacility.objects.filter(is_active=True)

    def get_serializer_context(self):
        return {"request": self.request}


class NearbyFacilitiesView(generics.ListAPIView):
    """
    Établissements proches triés par distance.
    Params: ?lat=3.848&lng=11.502&radius=10&type=hospital
    """
    serializer_class   = HealthFacilitySerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        from math import radians, sin, cos, sqrt, atan2
        lat    = float(self.request.query_params.get("lat", 3.848))
        lng    = float(self.request.query_params.get("lng", 11.502))
        radius = float(self.request.query_params.get("radius", 10))
        ftype  = self.request.query_params.get("type")

        qs = HealthFacility.objects.filter(
            is_active=True,
            latitude__isnull=False,
            longitude__isnull=False,
        )
        if ftype:
            qs = qs.filter(type=ftype)

        # Filtrer par rayon approximatif (1° ≈ 111km)
        lat_delta = radius / 111.0
        lng_delta = radius / (111.0 * cos(radians(lat)))
        qs = qs.filter(
            latitude__range=(lat - lat_delta, lat + lat_delta),
            longitude__range=(lng - lng_delta, lng + lng_delta),
        )
        return qs.prefetch_related("hours","specialties__specialty")

    def get_serializer_context(self):
        return {"request": self.request}
