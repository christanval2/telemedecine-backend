from django.db import models
from apps.users.models import User


class Notification(models.Model):
    TYPES = [
        ("appointment_reminder","Rappel RDV"),
        ("appointment_confirmed","RDV confirmé"),
        ("appointment_cancelled","RDV annulé"),
        ("new_message","Nouveau message"),
        ("ai_result","Résultat IA"),
        ("prescription_ready","Ordonnance prête"),
        ("medication_reminder","Rappel médicament"),
        ("payment_success","Paiement réussi"),
        ("payment_failed","Paiement échoué"),
        ("epidemic_alert","Alerte épidémique"),
        ("general","Général"),
    ]

    user       = models.ForeignKey(User, on_delete=models.CASCADE,
                                    related_name="notifications")
    type       = models.CharField(max_length=50, choices=TYPES)
    title      = models.CharField(max_length=150)
    body       = models.TextField()
    data       = models.JSONField(default=dict, blank=True)
    is_read    = models.BooleanField(default=False)
    sent_via   = models.JSONField(default=list, blank=True)  # ["push","sms"]
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "notifications"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} — {self.title}"


class PushToken(models.Model):
    PLATFORMS = [("android","Android"),("ios","iOS")]

    user      = models.ForeignKey(User, on_delete=models.CASCADE, related_name="push_tokens")
    token     = models.TextField()
    platform  = models.CharField(max_length=10, choices=PLATFORMS)
    is_active = models.BooleanField(default=True)
    created_at= models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table    = "push_tokens"
        unique_together = [("user","token")]


class EpidemicAlert(models.Model):
    SEVERITIES = [("watch","Vigilance"),("warning","Alerte"),("critical","Critique")]

    disease    = models.CharField(max_length=100)
    region     = models.CharField(max_length=100)
    city       = models.CharField(max_length=100, blank=True)
    severity   = models.CharField(max_length=20, choices=SEVERITIES)
    message    = models.TextField()
    source     = models.CharField(max_length=100, blank=True)
    is_active  = models.BooleanField(default=True)
    starts_at  = models.DateTimeField(auto_now_add=True)
    ends_at    = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    class Meta:
        db_table = "epidemic_alerts"
        ordering = ["-starts_at"]
