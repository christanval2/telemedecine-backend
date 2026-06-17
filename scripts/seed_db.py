"""
CamerDoc — Seed complet de la base de données
Usage : python scripts/seed_db.py
"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cameradoc.settings")
django.setup()


def seed_roles():
    from apps.users.models import Role
    roles = [
        (Role.PATIENT,    "Utilisateur patient de la plateforme"),
        (Role.DOCTOR,     "Médecin inscrit et vérifié"),
        (Role.PHARMACIST, "Pharmacien inscrit et vérifié"),
        (Role.ADMIN,      "Administrateur de la plateforme"),
    ]
    for name, desc in roles:
        r, created = Role.objects.get_or_create(name=name, defaults={"description": desc})
        print(f"  {'✅ Créé' if created else '⏭ Existant'} : Rôle {name}")


def seed_specialties():
    from apps.doctors.models import Specialty
    specialties = [
        "Médecine générale", "Pédiatrie", "Cardiologie", "Neurologie",
        "Dermatologie", "Gynécologie", "Ophtalmologie", "ORL",
        "Chirurgie générale", "Orthopédie", "Urologie", "Psychiatrie",
        "Pneumologie", "Gastro-entérologie", "Endocrinologie",
        "Infectiologie", "Hématologie", "Oncologie", "Radiologie",
        "Médecine interne",
    ]
    for name in specialties:
        s, created = Specialty.objects.get_or_create(name=name)
        print(f"  {'✅ Créé' if created else '⏭ Existant'} : Spécialité {name}")


def seed_admin():
    from apps.users.models import User, Role
    role, _ = Role.objects.get_or_create(name=Role.ADMIN)
    admin, created = User.objects.get_or_create(
        phone="+237699000001",
        defaults={
            "email":        "admin@camerdoc.cm",
            "role":         role,
            "is_active":    True,
            "is_verified":  True,
            "is_staff":     True,
            "is_superuser": True,
        }
    )
    if created:
        admin.set_password("Admin@2025!")
        admin.save()
        print("  ✅ Admin créé : +237699000001 / Admin@2025!")
    else:
        print("  ⏭ Admin déjà existant")


def seed_sample_doctor():
    from apps.users.models import User, Role
    from apps.doctors.models import DoctorProfile, Specialty, DoctorAvailability
    role, _ = Role.objects.get_or_create(name=Role.DOCTOR)
    user, created = User.objects.get_or_create(
        phone="+237699000002",
        defaults={"role": role, "is_active": True, "is_verified": True}
    )
    if created:
        user.set_password("Doctor@2025!")
        user.save()
    specialty = Specialty.objects.filter(name="Médecine générale").first()
    doctor, _ = DoctorProfile.objects.get_or_create(
        user=user,
        defaults={
            "first_name":       "Jean",
            "last_name":        "MBOCK",
            "license_number":   "CM-MED-2025-001",
            "specialty":        specialty,
            "years_experience": 10,
            "city":             "Yaoundé",
            "consultation_fee": 5000,
            "is_verified":      True,
            "bio":              "Médecin généraliste expérimenté, spécialisé en maladies tropicales.",
        }
    )
    for day in range(5):  # Lundi - Vendredi
        DoctorAvailability.objects.get_or_create(
            doctor=doctor, day_of_week=day,
            defaults={"start_time": "08:00", "end_time": "17:00"}
        )
    print("  ✅ Médecin exemple créé : Dr. Jean MBOCK")


def seed_facilities():
    from apps.facilities.models import HealthFacility
    facilities = [
        {"name": "Hôpital Central de Yaoundé",    "type": "hospital",      "city": "Yaoundé",
         "latitude": 3.8667, "longitude": 11.5167, "has_emergency": True, "is_open_24h": True},
        {"name": "Hôpital Général de Douala",      "type": "hospital",      "city": "Douala",
         "latitude": 4.0511, "longitude": 9.7679,  "has_emergency": True, "is_open_24h": True},
        {"name": "Clinique de la Cité Verte",      "type": "clinic",        "city": "Yaoundé",
         "latitude": 3.8734, "longitude": 11.5032, "has_emergency": False},
        {"name": "Pharmacie de la Gare",           "type": "pharmacy",      "city": "Yaoundé",
         "latitude": 3.8654, "longitude": 11.5219, "is_open_24h": False},
        {"name": "Laboratoire BIOMEX",             "type": "laboratory",    "city": "Douala",
         "latitude": 4.0480, "longitude": 9.7030},
        {"name": "Centre de Santé de Bafoussam",   "type": "health_center", "city": "Bafoussam",
         "latitude": 5.4737, "longitude": 10.4176},
        {"name": "Hôpital de District de Limbe",   "type": "hospital",      "city": "Limbe",
         "latitude": 4.0220, "longitude": 9.2040,  "has_emergency": True},
        {"name": "Pharmacie Sainte-Thérèse",       "type": "pharmacy",      "city": "Douala",
         "latitude": 4.0612, "longitude": 9.7100,  "is_open_24h": True},
    ]
    for f in facilities:
        obj, created = HealthFacility.objects.get_or_create(
            name=f["name"], defaults=f)
        print(f"  {'✅ Créé' if created else '⏭ Existant'} : {f['name']}")


def seed_sample_pharmacist():
    from apps.users.models import User, Role
    from apps.pharmacists.models import PharmacistProfile
    from apps.facilities.models import HealthFacility

    role, _ = Role.objects.get_or_create(name=Role.PHARMACIST)
    user, created = User.objects.get_or_create(
        phone="+237699000006",
        defaults={
            "email": "pharmacist@camerdoc.cm",
            "role": role,
            "is_active": True,
            "is_verified": True,
        }
    )
    if created:
        user.set_password("Pharmacist@2025!")
        user.save()
    elif not user.check_password("Pharmacist@2025!"):
        user.set_password("Pharmacist@2025!")
        user.save()

    profile, _ = PharmacistProfile.objects.get_or_create(
        user=user,
        defaults={
            "first_name": "Test",
            "last_name": "Pharmacist",
            "license_number": "CM-PHARM-2025-006",
            "pharmacy_name": "Pharmacie Test CamerDoc",
            "pharmacy_address": "Yaoundé, Cameroun",
            "city": "Yaoundé",
            "latitude": 3.8667,
            "longitude": 11.5167,
            "phone": "+237699000006",
            "is_open_24h": True,
            "has_delivery": True,
            "is_verified": True,
        }
    )
    if not profile.pharmacy_name:
        profile.pharmacy_name = "Pharmacie Test CamerDoc"
        profile.pharmacy_address = "Yaoundé, Cameroun"
        profile.city = "Yaoundé"
        profile.latitude = 3.8667
        profile.longitude = 11.5167
        profile.phone = "+237699000006"
        profile.is_open_24h = True
        profile.has_delivery = True
        profile.is_verified = True
        profile.save()

    HealthFacility.objects.update_or_create(
        name="Pharmacie Test CamerDoc",
        defaults={
            "type": "pharmacy",
            "address": "Yaoundé, Cameroun",
            "city": "Yaoundé",
            "region": "Centre",
            "phone": "+237699000006",
            "latitude": 3.8667,
            "longitude": 11.5167,
            "is_active": True,
            "is_open_24h": True,
            "has_emergency": False,
        }
    )
    print("  OK Pharmacien/pharmacie exemple créé : +237699000006")


def seed_app_settings():
    from apps.administration.models import AppSetting
    settings_data = [
        ("platform_name",        "CamerDoc",             "Nom de la plateforme"),
        ("platform_version",     "1.0.0",                "Version actuelle"),
        ("consultation_min_fee", "2000",                  "Tarif minimum consultation (XAF)"),
        ("otp_expiry_minutes",   "10",                    "Durée de validité OTP (minutes)"),
        ("max_ai_diagnoses",     "5",                     "Nombre max de diagnostics IA"),
        ("maintenance_mode",     "false",                 "Mode maintenance activé"),
        ("support_phone",        "+237699000000",         "Numéro de support"),
        ("support_email",        "support@camerdoc.cm",   "Email de support"),
    ]
    for key, value, desc in settings_data:
        s, created = AppSetting.objects.get_or_create(
            key=key, defaults={"value": value, "description": desc})
        print(f"  {'✅ Créé' if created else '⏭ Existant'} : Setting {key}")


if __name__ == "__main__":
    print("\n🌱 Initialisation de la base de données CamerDoc...\n")
    print("📋 Rôles :")
    seed_roles()
    print("\n🏥 Spécialités médicales :")
    seed_specialties()
    print("\n👤 Administrateur :")
    seed_admin()
    print("\n👨‍⚕️ Médecin exemple :")
    seed_sample_doctor()
    print("\n🏨 Établissements de santé :")
    seed_facilities()
    print("\n Pharmacien/pharmacie exemple :")
    seed_sample_pharmacist()
    print("\n⚙️ Paramètres application :")
    seed_app_settings()
    print("\n✅ Base de données initialisée avec succès !\n")


