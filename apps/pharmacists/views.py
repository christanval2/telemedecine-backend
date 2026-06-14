from rest_framework import generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from .models import PharmacistProfile
from .serializers import PharmacistProfileSerializer
from apps.users.permissions import IsPharmacist


class PharmacistListView(generics.ListAPIView):
    serializer_class   = PharmacistProfileSerializer
    permission_classes = [AllowAny]
    queryset           = PharmacistProfile.objects.filter(is_verified=True)


class PharmacistDetailView(generics.RetrieveAPIView):
    serializer_class   = PharmacistProfileSerializer
    permission_classes = [AllowAny]
    queryset           = PharmacistProfile.objects.filter(is_verified=True)


class MyPharmacistProfileView(generics.RetrieveUpdateAPIView):
    serializer_class   = PharmacistProfileSerializer
    permission_classes = [IsAuthenticated, IsPharmacist]
    parser_classes     = [MultiPartParser, FormParser]

    def get_object(self):
        return PharmacistProfile.objects.get(user=self.request.user)
