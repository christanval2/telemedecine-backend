from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import DrugStock, DrugOrder
from .serializers import DrugStockSerializer, DrugOrderSerializer
from apps.users.permissions import IsPatient, IsPharmacist
from apps.pharmacists.models import PharmacistProfile
from apps.facilities.models import HealthFacility


def resolve_pharmacist_from_id(raw_id):
    if not raw_id:
        return None

    pharmacist = PharmacistProfile.objects.filter(id=raw_id).first()
    if pharmacist:
        return pharmacist

    facility = HealthFacility.objects.filter(id=raw_id, type="pharmacy").first()
    if facility:
        profiles = list(PharmacistProfile.objects.filter(pharmacy_name=facility.name))
        for profile in profiles:
            if profile.drug_stocks.filter(is_available=True, quantity__gt=0).exists():
                return profile
        if profiles:
            return profiles[0]

    return get_object_or_404(PharmacistProfile, id=raw_id)


class DrugStockListView(generics.ListAPIView):
    """Stock d'une pharmacie (accessible aux patients)"""
    serializer_class   = DrugStockSerializer
    permission_classes = [IsAuthenticated]

    def get_pharmacist(self):
        return resolve_pharmacist_from_id(self.kwargs.get("pharmacist_id"))

    def get_queryset(self):
        pharmacist = self.get_pharmacist()
        return DrugStock.objects.filter(
            pharmacist=pharmacist,
            is_available=True, quantity__gt=0
        ).select_related("medication")


class MyStockView(generics.ListCreateAPIView):
    """Gestion du stock (côté pharmacien)"""
    serializer_class   = DrugStockSerializer
    permission_classes = [IsAuthenticated, IsPharmacist]

    def get_queryset(self):
        return DrugStock.objects.filter(pharmacist__user=self.request.user)

    def perform_create(self, serializer):
        pharmacist = PharmacistProfile.objects.get(user=self.request.user)
        serializer.save(pharmacist=pharmacist)


class StockDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class   = DrugStockSerializer
    permission_classes = [IsAuthenticated, IsPharmacist]

    def get_queryset(self):
        return DrugStock.objects.filter(pharmacist__user=self.request.user)


class LowStockAlertView(APIView):
    permission_classes = [IsAuthenticated, IsPharmacist]

    def get(self, request):
        low = DrugStock.objects.filter(
            pharmacist__user=request.user,
            quantity__lte=10
        )
        return Response(DrugStockSerializer(low, many=True).data)


class OrderCreateView(generics.CreateAPIView):
    serializer_class   = DrugOrderSerializer
    permission_classes = [IsAuthenticated, IsPatient]

    def create(self, request, *args, **kwargs):
        data = dict(request.data)
        pharmacist = resolve_pharmacist_from_id(request.data.get("pharmacist"))
        patient = request.user.patient_profile

        data["pharmacist"] = pharmacist.id
        data["patient"] = patient.id
        for item in data.get("items", []):
            quantity = int(item.get("quantity", 0))
            unit_price = item.get("unit_price", 0)
            item["subtotal"] = quantity * float(unit_price)

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        serializer.save()


class OrderListView(generics.ListAPIView):
    serializer_class   = DrugOrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_patient:
            return DrugOrder.objects.filter(patient__user=user)
        return DrugOrder.objects.filter(pharmacist__user=user)


class OrderUpdateStatusView(APIView):
    permission_classes = [IsAuthenticated, IsPharmacist]

    def patch(self, request, pk):
        order  = get_object_or_404(DrugOrder, pk=pk, pharmacist__user=request.user)
        new_st = request.data.get("status")
        valid  = [s[0] for s in DrugOrder.STATUSES]
        if new_st not in valid:
            return Response({"error": "Statut invalide."}, status=400)
        order.status = new_st
        order.save()
        return Response(DrugOrderSerializer(order).data)
