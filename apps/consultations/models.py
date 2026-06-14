from django.db import models
from apps.patients.models import PatientProfile
from apps.doctors.models import DoctorProfile


class Appointment(models.Model):
    TYPES    = [("chat","Chat"),("video","Vidéo"),("home_visit","Domicile")]
    STATUSES = [("pending","En attente"),("confirmed","Confirmé"),
                ("cancelled","Annulé"),("completed","Terminé"),("no_show","Absent")]

    patient             = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                            related_name="appointments")
    doctor              = models.ForeignKey(DoctorProfile,  on_delete=models.CASCADE,
                                            related_name="appointments")
    appointment_date    = models.DateField()
    start_time          = models.TimeField()
    end_time            = models.TimeField(null=True, blank=True)
    type                = models.CharField(max_length=20, choices=TYPES)
    status              = models.CharField(max_length=20, choices=STATUSES, default="pending")
    reason              = models.TextField(blank=True)
    cancellation_reason = models.TextField(blank=True)
    cancelled_by        = models.CharField(max_length=10, blank=True)
    reminder_sent       = models.BooleanField(default=False)
    created_at          = models.DateTimeField(auto_now_add=True)
    updated_at          = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "appointments"
        ordering = ["-appointment_date", "-start_time"]

    def __str__(self):
        return f"{self.patient} → {self.doctor} le {self.appointment_date}"


class Consultation(models.Model):
    STATUSES = [("in_progress","En cours"),("completed","Terminée"),("interrupted","Interrompue")]

    appointment      = models.OneToOneField(Appointment, on_delete=models.CASCADE,
                                             related_name="consultation")
    patient          = models.ForeignKey(PatientProfile, on_delete=models.CASCADE,
                                          related_name="consultations")
    doctor           = models.ForeignKey(DoctorProfile,  on_delete=models.CASCADE,
                                          related_name="consultations")
    started_at       = models.DateTimeField(null=True, blank=True)
    ended_at         = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.IntegerField(null=True, blank=True)
    chief_complaint  = models.TextField(blank=True)
    symptoms_noted   = models.TextField(blank=True)
    physical_exam    = models.TextField(blank=True)
    diagnosis        = models.TextField(blank=True)
    treatment_plan   = models.TextField(blank=True)
    doctor_notes     = models.TextField(blank=True)
    follow_up_needed = models.BooleanField(default=False)
    follow_up_date   = models.DateField(null=True, blank=True)
    recording_url    = models.URLField(blank=True)
    status           = models.CharField(max_length=20, choices=STATUSES, default="in_progress")
    created_at       = models.DateTimeField(auto_now_add=True)
    updated_at       = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "consultations"

    def __str__(self):
        return f"Consultation #{self.id} — {self.patient}"


class ConsultationMessage(models.Model):
    MSG_TYPES = [("text","Texte"),("image","Image"),("file","Fichier"),
                 ("audio","Audio"),("result","Résultat")]

    consultation = models.ForeignKey(Consultation, on_delete=models.CASCADE,
                                      related_name="messages")
    sender       = models.ForeignKey("users.User", on_delete=models.CASCADE)
    message_type = models.CharField(max_length=20, choices=MSG_TYPES, default="text")
    content      = models.TextField(blank=True)
    file         = models.FileField(upload_to="consultations/files/", null=True, blank=True)
    file_name    = models.CharField(max_length=100, blank=True)
    is_read      = models.BooleanField(default=False)
    sent_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "consultation_messages"
        ordering = ["sent_at"]


class DoctorReview(models.Model):
    consultation = models.OneToOneField(Consultation, on_delete=models.CASCADE,
                                         related_name="review")
    patient      = models.ForeignKey(PatientProfile, on_delete=models.CASCADE)
    doctor       = models.ForeignKey(DoctorProfile,  on_delete=models.CASCADE,
                                      related_name="reviews")
    rating       = models.IntegerField(choices=[(i,i) for i in range(1,6)])
    comment      = models.TextField(blank=True)
    is_anonymous = models.BooleanField(default=False)
    is_reported  = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "doctor_reviews"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Recalculer la note moyenne du médecin
        from django.db.models import Avg
        avg = DoctorReview.objects.filter(doctor=self.doctor).aggregate(Avg("rating"))
        self.doctor.average_rating = avg["rating__avg"] or 0
        self.doctor.total_reviews  = DoctorReview.objects.filter(doctor=self.doctor).count()
        self.doctor.save(update_fields=["average_rating","total_reviews"])
