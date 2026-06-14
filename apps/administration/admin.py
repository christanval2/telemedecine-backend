from django.contrib import admin
from .models import AdminAction, SystemLog, AppSetting


@admin.register(AdminAction)
class AdminActionAdmin(admin.ModelAdmin):
    list_display  = ["admin","action","target_type","target_id","created_at"]
    list_filter   = ["action","target_type"]
    search_fields = ["admin__phone","action"]
    readonly_fields = ["created_at"]


@admin.register(SystemLog)
class SystemLogAdmin(admin.ModelAdmin):
    list_display  = ["level","service","message","created_at"]
    list_filter   = ["level","service"]
    search_fields = ["message","service"]
    readonly_fields = ["created_at"]


@admin.register(AppSetting)
class AppSettingAdmin(admin.ModelAdmin):
    list_display  = ["key","value","updated_by","updated_at"]
    search_fields = ["key"]
