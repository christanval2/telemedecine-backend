from django.contrib import admin
from .models import HealthFacility, FacilityHours, FacilitySpecialty


class HoursInline(admin.TabularInline):
    model = FacilityHours
    extra = 0

class SpecialtyInline(admin.TabularInline):
    model = FacilitySpecialty
    extra = 0

@admin.register(HealthFacility)
class HealthFacilityAdmin(admin.ModelAdmin):
    list_display  = ["name","type","city","is_open_24h","has_emergency","is_active"]
    list_filter   = ["type","city","is_open_24h","has_emergency","is_active"]
    search_fields = ["name","city","address"]
    inlines       = [HoursInline, SpecialtyInline]
