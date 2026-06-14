from django.db import models
from apps.users.models import User


class AdminAction(models.Model):
    admin       = models.ForeignKey(User, on_delete=models.CASCADE,
                                     related_name="admin_actions")
    action      = models.CharField(max_length=100)
    target_type = models.CharField(max_length=50, blank=True)
    target_id   = models.IntegerField(null=True, blank=True)
    details     = models.JSONField(default=dict, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "admin_actions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.admin} — {self.action}"


class SystemLog(models.Model):
    LEVELS = [("INFO","INFO"),("WARNING","WARNING"),
              ("ERROR","ERROR"),("CRITICAL","CRITICAL")]

    level      = models.CharField(max_length=10, choices=LEVELS)
    service    = models.CharField(max_length=50, blank=True)
    message    = models.TextField()
    details    = models.JSONField(default=dict, blank=True)
    user       = models.ForeignKey(User, on_delete=models.SET_NULL,
                                    null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "system_logs"
        ordering = ["-created_at"]


class AppSetting(models.Model):
    key         = models.CharField(max_length=100, unique=True)
    value       = models.TextField()
    description = models.TextField(blank=True)
    updated_by  = models.ForeignKey(User, on_delete=models.SET_NULL,
                                     null=True, blank=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "app_settings"

    def __str__(self):
        return f"{self.key} = {self.value[:50]}"
