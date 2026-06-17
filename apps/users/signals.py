from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User
from apps.patients.models import PatientProfile
from apps.doctors.models import DoctorProfile
from apps.pharmacists.models import PharmacistProfile
from apps.facilities.models import HealthFacility


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """Create user profile and pharmacy facility."""
    if not created:
        return

    role = instance.role.name

    if role == "patient":
        PatientProfile.objects.get_or_create(user=instance)

    elif role == "doctor":
        DoctorProfile.objects.get_or_create(user=instance)

    elif role == "pharmacist":
        profile, _ = PharmacistProfile.objects.get_or_create(
            user=instance,
            defaults={
                "first_name": "Pharmacien",
                "last_name": "Test",
                "license_number": f"CM-PHARM-{instance.id:04d}",
                "pharmacy_name": f"Pharmacie CamerDoc {instance.id}",
                "pharmacy_address": "Yaounde, Cameroun",
                "city": "Yaounde",
                "phone": instance.phone or "",
                "is_verified": instance.is_verified,
            },
        )

        if not profile.pharmacy_name:
            profile.pharmacy_name = f"Pharmacie CamerDoc {instance.id}"
            profile.pharmacy_address = profile.pharmacy_address or "Yaounde, Cameroun"
            profile.city = profile.city or "Yaounde"
            profile.phone = profile.phone or instance.phone or ""
            profile.is_verified = instance.is_verified
            profile.save()

        HealthFacility.objects.get_or_create(
            name=profile.pharmacy_name,
            defaults={
                "type": "pharmacy",
                "address": profile.pharmacy_address or "Yaounde, Cameroun",
                "city": profile.city or "Yaounde",
                "region": "Centre",
                "phone": profile.phone or instance.phone or "",
                "latitude": profile.latitude or 3.8667,
                "longitude": profile.longitude or 11.5167,
                "is_active": True,
                "is_open_24h": profile.is_open_24h,
                "has_emergency": False,
            },
        )
