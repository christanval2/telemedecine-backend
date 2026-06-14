from django.db import models
from apps.patients.models import PatientProfile
from apps.doctors.models import DoctorProfile


class Medication(models.Model):
    name_commercial       = models.CharField(max_length=150)
    name_generic          = models.CharField(max_length=150, blank=True)
    category              = models.CharField(max_length=100, blank=True)
    description           = models.TextField(blank=True)
    indications           = models.TextField(blank=True)
    contraindications     = models.TextField(blank=True)
    side_effects          = models.TextField(blank=True)
    dosage_forms          = models.CharField(max_length=100, blank=True)
    requires_prescription = models.BooleanField(default=True)
    created_at            = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "medications"

    def __str__(self):
        return self.name_commercial


class Prescription(models.Model):
    STATUSES = [("active","Active"),("used","Utilisée"),
                ("expired","Expirée"),("cancelled","Annulée")]

    consultation       = models.OneToOneField("consultations.Consultation",
                                               on_delete=models.SET_NULL,
                                               null=True, blank=True,
                                               related_name="prescription")
    doctor             = models.ForeignKey(DoctorProfile,  on_delete=models.CASCADE,
                                            related_name="prescriptions")
    patient            = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                            related_name="prescriptions")
    prescription_number= models.CharField(max_length=30, unique=True)
    qr_code_url        = models.URLField(blank=True)
    issued_at          = models.DateTimeField(auto_now_add=True)
    valid_until        = models.DateField(null=True, blank=True)
    status             = models.CharField(max_length=20, choices=STATUSES, default="active")
    notes              = models.TextField(blank=True)
    digital_signature  = models.TextField(blank=True)

    class Meta:
        db_table = "prescriptions"
        ordering = ["-issued_at"]

    def __str__(self):
        return f"Ordonnance {self.prescription_number}"


class PrescriptionItem(models.Model):
    prescription         = models.ForeignKey(Prescription, on_delete=models.CASCADE,
                                              related_name="items")
    medication           = models.ForeignKey(Medication, on_delete=models.SET_NULL,
                                              null=True, blank=True)
    medication_name      = models.CharField(max_length=150)
    dosage               = models.CharField(max_length=100)
    frequency            = models.CharField(max_length=100)
    duration_days        = models.IntegerField(null=True, blank=True)
    quantity             = models.IntegerField(null=True, blank=True)
    special_instructions = models.TextField(blank=True)
    route                = models.CharField(max_length=50, blank=True)

    class Meta:
        db_table = "prescription_items"


class MedicationReminder(models.Model):
    patient              = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                              related_name="reminders")
    prescription_item    = models.ForeignKey(PrescriptionItem, on_delete=models.SET_NULL,
                                              null=True, blank=True)
    medication_name      = models.CharField(max_length=150)
    reminder_time        = models.TimeField()
    days_of_week         = models.JSONField(default=list)   # [0,1,2,3,4] = Lun-Ven
    start_date           = models.DateField()
    end_date             = models.DateField(null=True, blank=True)
    is_active            = models.BooleanField(default=True)
    created_at           = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "medication_reminders"


class MedicationIntakeLog(models.Model):
    STATUSES = [("pending","En attente"),("taken","Pris"),
                ("missed","Manqué"),("skipped","Sauté")]

    reminder     = models.ForeignKey(MedicationReminder, on_delete=models.CASCADE,
                                      related_name="intake_logs")
    scheduled_at = models.DateTimeField()
    taken_at     = models.DateTimeField(null=True, blank=True)
    status       = models.CharField(max_length=20, choices=STATUSES, default="pending")
    notes        = models.TextField(blank=True)

    class Meta:
        db_table = "medication_intake_logs"
        ordering = ["-scheduled_at"]
