"""Validateurs de données médicales."""
import re
from django.core.exceptions import ValidationError


def validate_license_number(value: str):
    """Valide un numéro de licence médicale camerounaise."""
    pattern = r"^CM-[A-Z]{2,5}-\d{4}-\d{3,6}$"
    if not re.match(pattern, str(value).upper()):
        raise ValidationError(
            f"Format invalide. Attendu : CM-MED-2024-001 ou CM-PHARM-2024-001"
        )


BLOOD_TYPES = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}


def validate_blood_type(value: str):
    if str(value).upper() not in BLOOD_TYPES:
        raise ValidationError(
            f"Groupe sanguin invalide. Valeurs acceptées : {', '.join(sorted(BLOOD_TYPES))}"
        )


def validate_dosage(value: str):
    """Valide un dosage médical (ex: '500mg', '5ml', '2cp')."""
    pattern = r"^\d+(\.\d+)?\s*(mg|ml|g|kg|cp|comprimé|gélule|sachet|UI|mcg)$"
    if not re.match(pattern, str(value).strip(), re.IGNORECASE):
        raise ValidationError(f"Format de dosage invalide : {value}")
