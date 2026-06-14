"""
CamerDoc — Seed de la base de médicaments camerounais
Usage : python scripts/seed_medications.py
"""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cameradoc.settings")
django.setup()

MEDICATIONS = [
    # ── Antipaludéens ──────────────────────────────────────────────────────
    {"name_commercial": "Coartem",        "name_generic": "Artéméther/Luméfantrine",
     "category": "Antipaludéen",
     "indications": "Paludisme simple à P. falciparum",
     "dosage_forms": "Comprimés 20/120mg",
     "side_effects": "Nausées, vomissements, maux de tête",
     "requires_prescription": True},
    {"name_commercial": "Artésunate",     "name_generic": "Artésunate",
     "category": "Antipaludéen",
     "indications": "Paludisme grave",
     "dosage_forms": "Injection, suppositoires",
     "requires_prescription": True},
    {"name_commercial": "Quinine",        "name_generic": "Quinine",
     "category": "Antipaludéen",
     "indications": "Paludisme grave, paludisme résistant",
     "dosage_forms": "Comprimés 300mg, solution injectable",
     "requires_prescription": True},
    {"name_commercial": "Chloroquine",    "name_generic": "Chloroquine",
     "category": "Antipaludéen",
     "indications": "Prophylaxie paludéenne (zones sensibles)",
     "dosage_forms": "Comprimés 100mg, 150mg",
     "requires_prescription": True},

    # ── Antibiotiques ──────────────────────────────────────────────────────
    {"name_commercial": "Amoxicilline 500",  "name_generic": "Amoxicilline",
     "category": "Antibiotique (pénicilline)",
     "indications": "Infections bactériennes : ORL, pulmonaires, urinaires",
     "dosage_forms": "Gélules 250mg, 500mg — Suspension pédiatrique",
     "contraindications": "Allergie aux pénicillines",
     "side_effects": "Diarrhée, éruption cutanée",
     "requires_prescription": True},
    {"name_commercial": "Flagyl 500",     "name_generic": "Métronidazole",
     "category": "Antibiotique/Antiparasitaire",
     "indications": "Amibiase, trichomonase, infections anaérobies",
     "dosage_forms": "Comprimés 250mg, 500mg — Suspension",
     "side_effects": "Nausées, goût métallique, vertiges",
     "requires_prescription": True},
    {"name_commercial": "Ciprofloxacine", "name_generic": "Ciprofloxacine",
     "category": "Antibiotique (fluoroquinolone)",
     "indications": "Infections urinaires, gastro-intestinales, respiratoires",
     "dosage_forms": "Comprimés 250mg, 500mg",
     "contraindications": "Grossesse, enfants < 18 ans",
     "requires_prescription": True},
    {"name_commercial": "Cotrimoxazole",  "name_generic": "Sulfaméthoxazole/Triméthoprime",
     "category": "Antibiotique",
     "indications": "Infections urinaires, prophylaxie VIH",
     "dosage_forms": "Comprimés 480mg, 960mg",
     "requires_prescription": True},
    {"name_commercial": "Doxycycline",    "name_generic": "Doxycycline",
     "category": "Antibiotique (tétracycline)",
     "indications": "Infections respiratoires, MST, prophylaxie paludisme",
     "dosage_forms": "Gélules 100mg",
     "contraindications": "Grossesse, enfants < 8 ans",
     "requires_prescription": True},

    # ── Analgésiques / Antipyrétiques ──────────────────────────────────────
    {"name_commercial": "Paracétamol 500", "name_generic": "Paracétamol",
     "category": "Analgésique/Antipyrétique",
     "indications": "Fièvre, douleurs légères à modérées",
     "dosage_forms": "Comprimés 500mg, sirop pédiatrique, suppositoires",
     "side_effects": "Hépatotoxicité en cas de surdosage",
     "requires_prescription": False},
    {"name_commercial": "Ibuprofène 400",  "name_generic": "Ibuprofène",
     "category": "AINS/Analgésique",
     "indications": "Douleurs, fièvre, inflammations",
     "dosage_forms": "Comprimés 200mg, 400mg",
     "contraindications": "Ulcère gastrique, grossesse T3, allergie AINS",
     "requires_prescription": False},
    {"name_commercial": "Aspirine 500",    "name_generic": "Acide acétylsalicylique",
     "category": "AINS/Analgésique/Antiagrégant",
     "indications": "Douleurs, fièvre, prévention cardiovasculaire",
     "dosage_forms": "Comprimés 75mg, 500mg",
     "contraindications": "Enfants < 12 ans (syndrome de Reye)",
     "requires_prescription": False},

    # ── Vitamines / Suppléments ────────────────────────────────────────────
    {"name_commercial": "Vitamine C 500",  "name_generic": "Acide ascorbique",
     "category": "Vitamine",
     "indications": "Carence en vitamine C, soutien immunitaire",
     "dosage_forms": "Comprimés effervescents 500mg, 1000mg",
     "requires_prescription": False},
    {"name_commercial": "Sulfate de fer",  "name_generic": "Sulfate ferreux",
     "category": "Antianémique",
     "indications": "Anémie ferriprive, carence en fer",
     "dosage_forms": "Comprimés 300mg",
     "side_effects": "Constipation, selles noires",
     "requires_prescription": False},
    {"name_commercial": "Acide folique",   "name_generic": "Acide folique",
     "category": "Vitamine B9",
     "indications": "Prévention malformations congénitales, anémie",
     "dosage_forms": "Comprimés 5mg",
     "requires_prescription": False},

    # ── Antidiarrhéiques / Probiotiques ───────────────────────────────────
    {"name_commercial": "Orasel",          "name_generic": "Solution de Réhydratation Orale",
     "category": "Antidiarrhéique/Réhydratant",
     "indications": "Diarrhée aiguë, déshydratation",
     "dosage_forms": "Sachets poudre à diluer",
     "requires_prescription": False},
    {"name_commercial": "Lopéramide",      "name_generic": "Lopéramide",
     "category": "Antidiarrhéique",
     "indications": "Diarrhée aiguë non infectieuse",
     "dosage_forms": "Gélules 2mg",
     "contraindications": "Diarrhée sanglante, colite infectieuse",
     "requires_prescription": False},

    # ── Antihistaminiques ─────────────────────────────────────────────────
    {"name_commercial": "Cétirizine 10",   "name_generic": "Cétirizine",
     "category": "Antihistaminique",
     "indications": "Rhinite allergique, urticaire",
     "dosage_forms": "Comprimés 10mg, sirop",
     "requires_prescription": False},
    {"name_commercial": "Loratadine",      "name_generic": "Loratadine",
     "category": "Antihistaminique",
     "indications": "Allergies, rhinite, urticaire",
     "dosage_forms": "Comprimés 10mg",
     "requires_prescription": False},

    # ── Antifongiques ─────────────────────────────────────────────────────
    {"name_commercial": "Fluconazole",     "name_generic": "Fluconazole",
     "category": "Antifongique",
     "indications": "Candidoses, cryptococcose",
     "dosage_forms": "Gélules 50mg, 150mg, 200mg",
     "requires_prescription": True},
    {"name_commercial": "Kétoconazole crème", "name_generic": "Kétoconazole",
     "category": "Antifongique topique",
     "indications": "Teignes, dermatophyties, candidoses cutanées",
     "dosage_forms": "Crème 2%, shampoing",
     "requires_prescription": False},

    # ── Antihypertenseurs ─────────────────────────────────────────────────
    {"name_commercial": "Amlodipine",      "name_generic": "Amlodipine",
     "category": "Antihypertenseur (inhibiteur calcique)",
     "indications": "Hypertension artérielle, angor",
     "dosage_forms": "Comprimés 5mg, 10mg",
     "requires_prescription": True},
    {"name_commercial": "Lisinopril",      "name_generic": "Lisinopril",
     "category": "Antihypertenseur (IEC)",
     "indications": "Hypertension, insuffisance cardiaque",
     "dosage_forms": "Comprimés 5mg, 10mg, 20mg",
     "requires_prescription": True},

    # ── Antidiabétiques ───────────────────────────────────────────────────
    {"name_commercial": "Metformine",      "name_generic": "Metformine",
     "category": "Antidiabétique",
     "indications": "Diabète de type 2",
     "dosage_forms": "Comprimés 500mg, 850mg, 1000mg",
     "side_effects": "Nausées, diarrhée, acidose lactique (rare)",
     "requires_prescription": True},

    # ── Antiparasitaires ──────────────────────────────────────────────────
    {"name_commercial": "Albendazole",     "name_generic": "Albendazole",
     "category": "Antiparasitaire",
     "indications": "Helminthiases (vers intestinaux)",
     "dosage_forms": "Comprimés 400mg",
     "requires_prescription": False},
    {"name_commercial": "Ivermectine",     "name_generic": "Ivermectine",
     "category": "Antiparasitaire",
     "indications": "Filariose, gale, onchocercose",
     "dosage_forms": "Comprimés 3mg, 6mg",
     "requires_prescription": True},
]


def seed():
    from apps.prescriptions.models import Medication
    print("\n💊 Seed médicaments CamerDoc...\n")
    created_count = 0
    for med in MEDICATIONS:
        obj, created = Medication.objects.get_or_create(
            name_commercial=med["name_commercial"],
            defaults=med,
        )
        status = "✅ Créé" if created else "⏭ Existant"
        print(f"  {status} : {med['name_commercial']}")
        if created:
            created_count += 1
    print(f"\n✅ {created_count} médicaments créés / {len(MEDICATIONS)} total\n")


if __name__ == "__main__":
    seed()
