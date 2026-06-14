from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import DrugStock, DrugOrder
from .serializers import DrugStockSerializer, DrugOrderSerializer
from apps.users.permissions import IsPatient, IsPharmacist
from apps.pharmacists.models import PharmacistProfile


class DrugStockListView(generics.ListAPIView):
    """Stock d'une pharmacie (accessible aux patients)"""
    serializer_class   = DrugStockSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DrugStock.objects.filter(
            pharmacist_id=self.kwargs["pharmacist_id"],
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

    def perform_create(self, serializer):
        patient = self.request.user.patient_profile
        serializer.save(patient=patient)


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
