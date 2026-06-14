from django.db import models
from apps.pharmacists.models import PharmacistProfile
from apps.patients.models import PatientProfile
from apps.prescriptions.models import Medication, Prescription


class DrugStock(models.Model):
    pharmacist    = models.ForeignKey(PharmacistProfile, on_delete=models.CASCADE,
                                       related_name="drug_stocks")
    medication    = models.ForeignKey(Medication, on_delete=models.CASCADE)
    quantity      = models.IntegerField(default=0)
    price         = models.DecimalField(max_digits=10, decimal_places=2)
    expiry_date   = models.DateField(null=True, blank=True)
    is_available  = models.BooleanField(default=True)
    low_stock_alert = models.IntegerField(default=10)
    updated_at    = models.DateTimeField(auto_now=True)

    class Meta:
        db_table        = "drug_stocks"
        unique_together = [("pharmacist","medication")]

    def __str__(self):
        return f"{self.medication} — {self.pharmacist.pharmacy_name}"

    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_alert


class DrugOrder(models.Model):
    STATUSES = [("pending","En attente"),("confirmed","Confirmé"),
                ("ready","Prêt"),("delivering","En livraison"),
                ("delivered","Livré"),("cancelled","Annulé")]
    DELIVERY_TYPES = [("pickup","Retrait"),("delivery","Livraison")]

    patient          = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                          related_name="drug_orders")
    pharmacist       = models.ForeignKey(PharmacistProfile, on_delete=models.CASCADE,
                                          related_name="orders")
    prescription     = models.ForeignKey(Prescription, on_delete=models.SET_NULL,
                                          null=True, blank=True)
    order_number     = models.CharField(max_length=30, unique=True)
    status           = models.CharField(max_length=20, choices=STATUSES, default="pending")
    total_amount     = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    delivery_type    = models.CharField(max_length=20, choices=DELIVERY_TYPES)
    delivery_address = models.TextField(blank=True)
    qr_code_url      = models.URLField(blank=True)
    notes            = models.TextField(blank=True)
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "drug_orders"
        ordering = ["-created_at"]


class DrugOrderItem(models.Model):
    order          = models.ForeignKey(DrugOrder, on_delete=models.CASCADE,
                                        related_name="items")
    medication     = models.ForeignKey(Medication, on_delete=models.CASCADE)
    medication_name= models.CharField(max_length=150)
    quantity       = models.IntegerField()
    unit_price     = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal       = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = "drug_order_items"
