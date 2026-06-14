"""Validateurs de numéros de téléphone camerounais."""
import re
from django.core.exceptions import ValidationError


def validate_cameroonian_phone(value: str):
    """Valide un numéro camerounais (+237 6/7XX XXX XXX)."""
    pattern = r"^\+?237[67]\d{8}$"
    clean   = re.sub(r"\s", "", str(value))
    if not re.match(pattern, clean):
        raise ValidationError(
            f"{value} n'est pas un numéro camerounais valide (+237 6XXXXXXXXX)."
        )


def validate_mtn_number(value: str):
    """Valide un numéro MTN Cameroun (67X, 650-659, 680-689)."""
    clean = re.sub(r"\D", "", str(value))
    if clean.startswith("237"):
        clean = clean[3:]
    mtn_prefixes = ("670","671","672","673","674","675","676","677","678","679",
                    "650","651","652","653","654","655","656","657","658","659",
                    "680","681","682","683","684","685","686","687","688","689")
    if not any(clean.startswith(p) for p in mtn_prefixes):
        raise ValidationError(f"{value} n'est pas un numéro MTN valide.")


def validate_orange_number(value: str):
    """Valide un numéro Orange Cameroun (69X, 655-659)."""
    clean = re.sub(r"\D", "", str(value))
    if clean.startswith("237"):
        clean = clean[3:]
    orange_prefixes = ("690","691","692","693","694","695","696","697","698","699")
    if not any(clean.startswith(p) for p in orange_prefixes):
        raise ValidationError(f"{value} n'est pas un numéro Orange valide.")
