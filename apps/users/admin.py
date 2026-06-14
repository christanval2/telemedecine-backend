from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Role, OTPCode, LoginHistory


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ["name", "description"]


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display  = ["phone", "email", "role", "is_active", "is_verified",
                     "is_blocked", "created_at"]
    list_filter   = ["role", "is_active", "is_verified", "is_blocked"]
    search_fields = ["phone", "email"]
    ordering      = ["-created_at"]
    fieldsets     = (
        (None,           {"fields": ("phone", "email", "password")}),
        ("Rôle",         {"fields": ("role",)}),
        ("Statut",       {"fields": ("is_active", "is_verified", "is_blocked",
                                     "is_staff", "is_superuser")}),
        ("Dates",        {"fields": ("last_login", "created_at")}),
    )
    readonly_fields  = ["created_at", "last_login"]
    add_fieldsets    = (
        (None, {"fields": ("phone", "email", "password1", "password2", "role")}),
    )


@admin.register(OTPCode)
class OTPAdmin(admin.ModelAdmin):
    list_display = ["user", "code", "type", "is_used", "expires_at"]
    list_filter  = ["type", "is_used"]


@admin.register(LoginHistory)
class LoginHistoryAdmin(admin.ModelAdmin):
    list_display = ["user", "ip_address", "status", "created_at"]
    list_filter  = ["status"]
