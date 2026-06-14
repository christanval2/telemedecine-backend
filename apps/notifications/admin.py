from django.contrib import admin
from .models import Notification, PushToken, EpidemicAlert


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display  = ["user", "type", "title", "is_read", "created_at"]
    list_filter   = ["type", "is_read"]
    search_fields = ["user__phone", "title"]
    actions       = ["mark_read"]

    def mark_read(self, request, qs):
        qs.update(is_read=True)
    mark_read.short_description = "Marquer comme lues"


@admin.register(EpidemicAlert)
class EpidemicAlertAdmin(admin.ModelAdmin):
    list_display  = ["disease", "region", "severity", "is_active", "starts_at"]
    list_filter   = ["severity", "is_active", "region"]
    search_fields = ["disease", "region"]
