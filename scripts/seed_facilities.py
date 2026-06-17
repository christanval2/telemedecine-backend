"""
CamerDoc — Seed des établissements de santé du Cameroun
Usage : python scripts/seed_facilities.py
"""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cameradoc.settings")
django.setup()

FACILITIES = [
    # ── Yaoundé ────────────────────────────────────────────────────────────
    {"name": "Hôpital Central de Yaoundé",         "type": "hospital",
     "city": "Yaoundé", "region": "Centre",
     "address": "Rue de l'Hôpital, Centre-ville",
     "latitude": 3.8667, "longitude": 11.5167,
     "phone": "+237222231533",
     "has_emergency": True, "is_open_24h": True},
    {"name": "Hôpital Général de Yaoundé",          "type": "hospital",
     "city": "Yaoundé", "region": "Centre",
     "address": "Quartier du Lac, Yaoundé",
     "latitude": 3.8650, "longitude": 11.5200,
     "has_emergency": True, "is_open_24h": True},
    {"name": "Centre Hospitalier et Universitaire (CHUY)", "type": "hospital",
     "city": "Yaoundé", "region": "Centre",
     "latitude": 3.8700, "longitude": 11.5180,
     "has_emergency": True, "is_open_24h": True},
    {"name": "Clinique de la Cité Verte",           "type": "clinic",
     "city": "Yaoundé", "region": "Centre",
     "address": "Cité Verte",
     "latitude": 3.8734, "longitude": 11.5032,
     "phone": "+237222217654"},
    {"name": "Pharmacie de la Gare Centrale",       "type": "pharmacy",
     "city": "Yaoundé", "region": "Centre",
     "latitude": 3.8654, "longitude": 11.5219,
     "is_open_24h": False},
    {"name": "Pharmacie du Marché Central",         "type": "pharmacy",
     "city": "Yaoundé", "region": "Centre",
     "latitude": 3.8670, "longitude": 11.5200,
     "is_open_24h": True},
    {"name": "Pharmacie Test CamerDoc",         "type": "pharmacy",
     "city": "Yaoundé", "region": "Centre",
     "address": "Yaoundé, Cameroun",
     "latitude": 3.8667, "longitude": 11.5167,
     "phone": "+237699000006",
     "is_open_24h": True},
    {"name": "Laboratoire BIOMEX Yaoundé",          "type": "laboratory",
     "city": "Yaoundé", "region": "Centre",
     "latitude": 3.8720, "longitude": 11.5140},

    # ── Douala ─────────────────────────────────────────────────────────────
    {"name": "Hôpital Général de Douala",            "type": "hospital",
     "city": "Douala", "region": "Littoral",
     "address": "Boulevard de la République, Douala",
     "latitude": 4.0511, "longitude": 9.7679,
     "phone": "+237233427343",
     "has_emergency": True, "is_open_24h": True},
    {"name": "Hôpital Laquintinie de Douala",        "type": "hospital",
     "city": "Douala", "region": "Littoral",
     "latitude": 4.0480, "longitude": 9.7030,
     "has_emergency": True, "is_open_24h": True},
    {"name": "Polyclinique de Bonanjo",              "type": "clinic",
     "city": "Douala", "region": "Littoral",
     "address": "Bonanjo, Douala",
     "latitude": 4.0440, "longitude": 9.7020},
    {"name": "Pharmacie Sainte-Thérèse Douala",     "type": "pharmacy",
     "city": "Douala", "region": "Littoral",
     "latitude": 4.0612, "longitude": 9.7100,
     "is_open_24h": True},
    {"name": "Laboratoire Pasteur Douala",           "type": "laboratory",
     "city": "Douala", "region": "Littoral",
     "latitude": 4.0500, "longitude": 9.7050},

    # ── Bafoussam ──────────────────────────────────────────────────────────
    {"name": "Hôpital Régional de Bafoussam",       "type": "hospital",
     "city": "Bafoussam", "region": "Ouest",
     "latitude": 5.4737, "longitude": 10.4176,
     "has_emergency": True, "is_open_24h": True},
    {"name": "Centre de Santé de Bafoussam",        "type": "health_center",
     "city": "Bafoussam", "region": "Ouest",
     "latitude": 5.4720, "longitude": 10.4160},

    # ── Limbe ──────────────────────────────────────────────────────────────
    {"name": "Hôpital de District de Limbe",         "type": "hospital",
     "city": "Limbe", "region": "Sud-Ouest",
     "latitude": 4.0220, "longitude": 9.2040,
     "has_emergency": True},

    # ── Garoua ─────────────────────────────────────────────────────────────
    {"name": "Hôpital Régional de Garoua",          "type": "hospital",
     "city": "Garoua", "region": "Nord",
     "latitude": 9.3070, "longitude": 13.3970,
     "has_emergency": True, "is_open_24h": True},

    # ── Maroua ─────────────────────────────────────────────────────────────
    {"name": "Hôpital Régional de Maroua",          "type": "hospital",
     "city": "Maroua", "region": "Extrême-Nord",
     "latitude": 10.5960, "longitude": 14.3240,
     "has_emergency": True},

    # ── Ngaoundéré ─────────────────────────────────────────────────────────
    {"name": "Hôpital Régional de Ngaoundéré",      "type": "hospital",
     "city": "Ngaoundéré", "region": "Adamaoua",
     "latitude": 7.3220, "longitude": 13.5840,
     "has_emergency": True},

    # ── Bertoua ────────────────────────────────────────────────────────────
    {"name": "Hôpital Régional de Bertoua",         "type": "hospital",
     "city": "Bertoua", "region": "Est",
     "latitude": 4.5780, "longitude": 13.6840,
     "has_emergency": True},

    # ── Kribi ──────────────────────────────────────────────────────────────
    {"name": "Hôpital de District de Kribi",         "type": "hospital",
     "city": "Kribi", "region": "Sud",
     "latitude": 2.9400, "longitude": 9.9070},
    {"name": "Pharmacie des Cocotiers Kribi",        "type": "pharmacy",
     "city": "Kribi", "region": "Sud",
     "latitude": 2.9380, "longitude": 9.9060},
]


def seed():
    from apps.facilities.models import HealthFacility
    print("\n🏥 Seed établissements de santé...\n")
    created_count = 0
    for f in FACILITIES:
        obj, created = HealthFacility.objects.get_or_create(
            name=f["name"],
            defaults={**f, "is_active": True},
        )
        status = "✅ Créé" if created else "⏭ Existant"
        print(f"  {status} : {f['name']} ({f['city']})")
        if created:
            created_count += 1
    print(f"\n✅ {created_count} établissements créés / {len(FACILITIES)} total\n")


if __name__ == "__main__":
    seed()

