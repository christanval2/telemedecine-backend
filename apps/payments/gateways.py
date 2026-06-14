"""
Façade abstraite pour les passerelles de paiement.
Permet d'ajouter facilement de nouvelles passerelles (Stripe, PayDunya, etc.)
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class PaymentRequest:
    phone:       str
    amount:      Decimal
    reference:   str
    description: str
    currency:    str = "XAF"


@dataclass
class PaymentResult:
    success:           bool
    external_reference: str
    status:            str
    message:           str = ""


class BaseGateway(ABC):
    """Interface commune pour toutes les passerelles."""

    @abstractmethod
    def initiate(self, request: PaymentRequest) -> PaymentResult:
        pass

    @abstractmethod
    def check_status(self, external_ref: str) -> dict:
        pass


class MockGateway(BaseGateway):
    """Passerelle simulée pour les tests."""

    def initiate(self, request: PaymentRequest) -> PaymentResult:
        return PaymentResult(
            success=True,
            external_reference=f"MOCK-{request.reference}",
            status="pending",
            message="Simulation paiement",
        )

    def check_status(self, external_ref: str) -> dict:
        return {"status": "success", "details": {"mock": True}}
