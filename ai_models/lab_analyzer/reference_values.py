"""
CamerDoc — Valeurs de référence biologiques normales
Adaptées à la population adulte camerounaise
"""

LAB_REFERENCE_VALUES = {
    # ─── Numération Formule Sanguine (NFS) ──────────────────────────────────
    "hemoglobine_homme":     {"min": 13.0, "max": 17.5, "unit": "g/dL", "label": "Hémoglobine (H)"},
    "hemoglobine_femme":     {"min": 12.0, "max": 16.0, "unit": "g/dL", "label": "Hémoglobine (F)"},
    "globules_rouges_homme": {"min": 4.5,  "max": 5.9,  "unit": "T/L",  "label": "Globules rouges (H)"},
    "globules_rouges_femme": {"min": 3.8,  "max": 5.2,  "unit": "T/L",  "label": "Globules rouges (F)"},
    "globules_blancs":       {"min": 4.0,  "max": 10.0, "unit": "G/L",  "label": "Globules blancs"},
    "plaquettes":            {"min": 150,  "max": 400,  "unit": "G/L",  "label": "Plaquettes"},
    "hematocrite_homme":     {"min": 40,   "max": 52,   "unit": "%",    "label": "Hématocrite (H)"},
    "hematocrite_femme":     {"min": 36,   "max": 46,   "unit": "%",    "label": "Hématocrite (F)"},
    "neutrophiles":          {"min": 1.8,  "max": 7.5,  "unit": "G/L",  "label": "Neutrophiles"},
    "lymphocytes":           {"min": 1.0,  "max": 4.0,  "unit": "G/L",  "label": "Lymphocytes"},
    "monocytes":             {"min": 0.2,  "max": 1.0,  "unit": "G/L",  "label": "Monocytes"},
    "eosinophiles":          {"min": 0.0,  "max": 0.5,  "unit": "G/L",  "label": "Éosinophiles"},

    # ─── Glycémie ────────────────────────────────────────────────────────────
    "glycemie_jeun":         {"min": 0.70, "max": 1.10, "unit": "g/L",  "label": "Glycémie à jeun"},
    "glycemie_post":         {"min": 0.70, "max": 1.40, "unit": "g/L",  "label": "Glycémie post-prandiale"},
    "hba1c":                 {"min": 4.0,  "max": 5.7,  "unit": "%",    "label": "HbA1c"},

    # ─── Fonction rénale ─────────────────────────────────────────────────────
    "creatinine_homme":      {"min": 7.0,  "max": 13.0, "unit": "mg/L", "label": "Créatinine (H)"},
    "creatinine_femme":      {"min": 5.0,  "max": 10.0, "unit": "mg/L", "label": "Créatinine (F)"},
    "uree":                  {"min": 0.15, "max": 0.45, "unit": "g/L",  "label": "Urée"},

    # ─── Fonction hépatique ──────────────────────────────────────────────────
    "alat":                  {"min": 7,    "max": 56,   "unit": "UI/L", "label": "ALAT (TGP)"},
    "asat":                  {"min": 10,   "max": 40,   "unit": "UI/L", "label": "ASAT (TGO)"},
    "bilirubine_totale":     {"min": 0.2,  "max": 1.2,  "unit": "mg/dL","label": "Bilirubine totale"},
    "phosphatase_alcaline":  {"min": 44,   "max": 147,  "unit": "UI/L", "label": "Phosphatases alcalines"},

    # ─── Lipides ─────────────────────────────────────────────────────────────
    "cholesterol_total":     {"min": 0.0,  "max": 2.0,  "unit": "g/L",  "label": "Cholestérol total"},
    "ldl":                   {"min": 0.0,  "max": 1.3,  "unit": "g/L",  "label": "LDL Cholestérol"},
    "hdl_homme":             {"min": 0.4,  "max": 10.0, "unit": "g/L",  "label": "HDL Cholestérol (H)"},
    "hdl_femme":             {"min": 0.5,  "max": 10.0, "unit": "g/L",  "label": "HDL Cholestérol (F)"},
    "triglycerides":         {"min": 0.0,  "max": 1.5,  "unit": "g/L",  "label": "Triglycérides"},

    # ─── Thyroïde ────────────────────────────────────────────────────────────
    "tsh":                   {"min": 0.4,  "max": 4.0,  "unit": "mUI/L","label": "TSH"},
    "t4_libre":              {"min": 9.0,  "max": 23.0, "unit": "pmol/L","label": "T4 libre"},

    # ─── CRP / Inflammation ──────────────────────────────────────────────────
    "crp":                   {"min": 0.0,  "max": 6.0,  "unit": "mg/L", "label": "CRP"},
    "vs":                    {"min": 0,    "max": 20,   "unit": "mm/h", "label": "VS (1ère heure)"},

    # ─── Urinaire ────────────────────────────────────────────────────────────
    "ph_urine":              {"min": 5.0,  "max": 8.0,  "unit": "",     "label": "pH urinaire"},
}


def get_status(param_name: str, value: float, gender: str = "homme") -> str:
    """
    Retourne 'normal', 'high' ou 'low' pour une valeur donnée.
    """
    # Chercher la clé genrée si elle existe
    key = f"{param_name}_{gender}" if f"{param_name}_{gender}" in LAB_REFERENCE_VALUES else param_name
    ref = LAB_REFERENCE_VALUES.get(key)
    if not ref:
        return "unknown"
    if value < ref["min"]: return "low"
    if value > ref["max"]: return "high"
    return "normal"


def get_interpretation(param: str, status: str) -> str:
    """Retourne une explication courte de l'anomalie."""
    if status == "normal":
        return "Normal"
    interpretations = {
        ("hemoglobine", "low"):        "Anémie possible. Consultez un médecin.",
        ("hemoglobine", "high"):       "Polyglobulie. Consultez un médecin.",
        ("glycemie_jeun", "high"):     "Glycémie élevée. Risque de diabète. Consultez.",
        ("glycemie_jeun", "low"):      "Hypoglycémie. Mangez quelque chose de sucré rapidement.",
        ("creatinine", "high"):        "Fonction rénale potentiellement altérée.",
        ("crp", "high"):               "Signe d'inflammation ou d'infection.",
        ("globules_blancs", "high"):   "Leucocytose. Possible infection bactérienne.",
        ("globules_blancs", "low"):    "Leucopénie. Système immunitaire affaibli.",
        ("plaquettes", "low"):         "Thrombopénie. Risque hémorragique.",
        ("alat", "high"):              "Enzymes hépatiques élevées. Possible atteinte du foie.",
        ("asat", "high"):              "Enzymes hépatiques élevées. Possible atteinte du foie.",
        ("cholesterol_total", "high"): "Hypercholestérolémie. Risque cardiovasculaire.",
        ("triglycerides", "high"):     "Triglycérides élevés. Régime alimentaire à revoir.",
        ("tsh", "high"):               "Hypothyroïdie possible. Consultez un endocrinologue.",
        ("tsh", "low"):                "Hyperthyroïdie possible. Consultez un endocrinologue.",
    }
    # Recherche partielle
    for (p, s), msg in interpretations.items():
        if p in param and s == status:
            return msg
    return "Valeur anormale. Consultez un médecin."
