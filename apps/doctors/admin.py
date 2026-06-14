from django.contrib import admin
from .models import DoctorProfile, Specialty, DoctorAvailability, DoctorDiploma


class AvailabilityInline(admin.TabularInline):
    model  = DoctorAvailability
    extra  = 0

class DiplomaInline(admin.TabularInline):
    model  = DoctorDiploma
    extra  = 0


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display  = ["name", "description"]
    search_fields = ["name"]


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display   = ["full_name", "specialty", "city", "is_verified",
                      "is_available", "average_rating", "created_at"]
    list_filter    = ["specialty", "city", "is_verified", "is_available"]
    search_fields  = ["first_name", "last_name", "license_number"]
    readonly_fields = ["average_rating", "total_reviews", "created_at", "updated_at"]
    inlines        = [AvailabilityInline, DiplomaInline]
    actions        = ["verify_doctors", "unverify_doctors"]

    def verify_doctors(self, request, qs):
        qs.update(is_verified=True)
    verify_doctors.short_description = "Vérifier les médecins sélectionnés"

    def unverify_doctors(self, request, qs):
        qs.update(is_verified=False)
    unverify_doctors.short_description = "Retirer la vérification"
