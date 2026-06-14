"""Exceptions métier CamerDoc."""
from rest_framework.exceptions import APIException
from rest_framework import status


class CamerDocException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Une erreur est survenue."
    default_code   = "error"


class NotFoundError(CamerDocException):
    status_code    = status.HTTP_404_NOT_FOUND
    default_detail = "Ressource introuvable."
    default_code   = "not_found"


class PermissionDeniedError(CamerDocException):
    status_code    = status.HTTP_403_FORBIDDEN
    default_detail = "Accès non autorisé."
    default_code   = "permission_denied"


class ValidationError(CamerDocException):
    status_code    = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "Données invalides."
    default_code   = "validation_error"


class PaymentError(CamerDocException):
    status_code    = status.HTTP_402_PAYMENT_REQUIRED
    default_detail = "Erreur de paiement."
    default_code   = "payment_error"


class AIServiceError(CamerDocException):
    status_code    = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "Le service IA est temporairement indisponible."
    default_code   = "ai_service_error"


class OTPExpiredError(CamerDocException):
    status_code    = status.HTTP_410_GONE
    default_detail = "Code OTP expiré ou invalide."
    default_code   = "otp_expired"


class DoctorNotVerifiedError(CamerDocException):
    status_code    = status.HTTP_403_FORBIDDEN
    default_detail = "Votre compte médecin n'est pas encore vérifié."
    default_code   = "doctor_not_verified"
