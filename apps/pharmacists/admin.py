from django.contrib import admin
from .models import PharmacistProfile, PharmacyHours


class HoursInline(admin.TabularInline):
    model = PharmacyHours
    extra = 0


@admin.register(PharmacistProfile)
class PharmacistProfileAdmin(admin.ModelAdmin):
    list_display  = ["pharmacy_name", "city", "is_verified",
                     "is_open_24h", "has_delivery"]
    list_filter   = ["is_verified", "is_open_24h", "has_delivery", "city"]
    search_fields = ["pharmacy_name", "first_name", "last_name"]
    inlines       = [HoursInline]
    actions       = ["verify_pharmacists"]

    def verify_pharmacists(self, request, qs):
        qs.update(is_verified=True)
    verify_pharmacists.short_description = "Vérifier les pharmaciens sélectionnés"
