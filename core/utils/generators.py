"""
CamerDoc — Générateurs de références uniques
"""
import uuid
import random
import string
from django.utils import timezone


def generate_otp(length: int = 6) -> str:
    """Génère un code OTP numérique à 6 chiffres."""
    return "".join(random.choices(string.digits, k=length))


def generate_transaction_ref() -> str:
    """Génère une référence de transaction unique."""
    ts  = timezone.now().strftime("%Y%m%d%H%M%S")
    uid = uuid.uuid4().hex[:6].upper()
    return f"TXN-{ts}-{uid}"


def generate_order_number() -> str:
    uid = uuid.uuid4().hex[:8].upper()
    return f"ORD-{uid}"


def generate_invoice_number() -> str:
    ts  = timezone.now().strftime("%Y%m")
    uid = uuid.uuid4().hex[:6].upper()
    return f"INV-{ts}-{uid}"
