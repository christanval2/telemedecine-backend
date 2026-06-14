"""Fonctions utilitaires générales."""
import re


def format_phone(phone: str) -> str:
    """Normalise un numéro camerounais au format +237XXXXXXXXX."""
    digits = re.sub(r"\D", "", phone)
    if digits.startswith("237") and len(digits) == 12:
        return f"+{digits}"
    if len(digits) == 9:
        return f"+237{digits}"
    return phone


def mask_phone(phone: str) -> str:
    """Masque partiellement un numéro : +237 6XX XXX **45 → +237 6XX XXX **"""
    if not phone or len(phone) < 6:
        return phone
    return phone[:-4] + "****"


def bytes_to_mb(size_bytes: int) -> float:
    """Convertit des octets en mégaoctets."""
    return round(size_bytes / (1024 * 1024), 2)


def truncate_text(text: str, max_length: int = 100) -> str:
    """Tronque un texte avec des ellipses."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def camelize(snake_str: str) -> str:
    """Convertit snake_case en camelCase."""
    parts = snake_str.split("_")
    return parts[0] + "".join(p.title() for p in parts[1:])


def is_cameroonian_phone(phone: str) -> bool:
    """Vérifie si un numéro est camerounais (+237 6/7...)."""
    pattern = r"^\+?237[67]\d{8}$"
    return bool(re.match(pattern, re.sub(r"\s", "", phone)))
