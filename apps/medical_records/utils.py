"""Utilitaires pour le module dossier médical."""
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)

# Plages normales pour les constantes vitales
VITAL_RANGES = {
    "systolic_bp":  {"min": 90,  "max": 140, "unit": "mmHg", "label": "Tension systolique"},
    "diastolic_bp": {"min": 60,  "max": 90,  "unit": "mmHg", "label": "Tension diastolique"},
    "heart_rate":   {"min": 60,  "max": 100, "unit": "bpm",  "label": "Fréquence cardiaque"},
    "temperature":  {"min": 36.1,"max": 37.2,"unit": "°C",   "label": "Température"},
    "spo2":         {"min": 95,  "max": 100, "unit": "%",     "label": "Saturation O2"},
    "blood_glucose":{"min": 0.7, "max": 1.1, "unit": "g/L",  "label": "Glycémie"},
    "respiratory_rate":{"min": 12,"max": 20, "unit": "/min",  "label": "Fréquence respiratoire"},
}


def get_vital_status(parameter: str, value: float) -> str:
    """Retourne 'normal', 'high', 'low' ou 'unknown' pour une constante vitale."""
    ranges = VITAL_RANGES.get(parameter)
    if not ranges:
        return "unknown"
    if value < ranges["min"]:
        return "low"
    if value > ranges["max"]:
        return "high"
    return "normal"


def generate_health_summary(patient_id: int) -> dict:
    """
    Génère un résumé de santé du patient basé sur ses dernières constantes.
    Retourne un dict avec les alertes et recommandations.
    """
    from apps.medical_records.models import VitalSign
    from apps.patients.models        import PatientProfile

    try:
        patient = PatientProfile.objects.get(id=patient_id)
        latest  = VitalSign.objects.filter(patient=patient).order_by("-recorded_at").first()

        if not latest:
            return {"alerts": [], "recommendations": ["Aucune constante enregistrée."], "score": None}

        alerts = []
        for field, ranges in VITAL_RANGES.items():
            val = getattr(latest, field, None)
            if val is None:
                continue
            status = get_vital_status(field, float(val))
            if status != "normal":
                alerts.append({
                    "parameter": ranges["label"],
                    "value":     f"{val} {ranges['unit']}",
                    "status":    status,
                    "norm":      f"{ranges['min']}–{ranges['max']} {ranges['unit']}",
                })

        recommendations = []
        if alerts:
            recommendations.append(
                f"{len(alerts)} paramètre(s) anormal(aux). Consultez un médecin."
            )
        else:
            recommendations.append("Toutes les constantes sont dans les normes. ✅")

        return {
            "alerts":          alerts,
            "recommendations": recommendations,
            "last_record":     str(latest.recorded_at),
            "alert_count":     len(alerts),
        }
    except Exception as e:
        logger.error(f"Erreur génération résumé santé patient #{patient_id}: {e}")
        return {"alerts": [], "recommendations": [], "error": str(e)}


def calculate_bmi(weight_kg: float, height_cm: float) -> dict:
    """Calcule l'IMC et retourne la catégorie OMS."""
    if not weight_kg or not height_cm or height_cm == 0:
        return {"bmi": None, "category": None}
    h   = height_cm / 100
    bmi = round(weight_kg / (h * h), 1)
    if bmi < 18.5:
        category = "Insuffisance pondérale"
    elif bmi < 25:
        category = "Poids normal"
    elif bmi < 30:
        category = "Surpoids"
    elif bmi < 35:
        category = "Obésité modérée"
    elif bmi < 40:
        category = "Obésité sévère"
    else:
        category = "Obésité morbide"
    return {"bmi": bmi, "category": category}
