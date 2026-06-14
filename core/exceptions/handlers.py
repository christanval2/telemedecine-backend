"""
CamerDoc — Gestionnaire global des exceptions API
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        error_data = {
            "success": False,
            "status_code": response.status_code,
            "errors": response.data,
        }
        # Aplatir les erreurs de validation DRF
        if isinstance(response.data, dict):
            messages = []
            for field, errors in response.data.items():
                if isinstance(errors, list):
                    for err in errors:
                        messages.append(f"{field}: {err}" if field != "non_field_errors" else str(err))
                else:
                    messages.append(str(errors))
            error_data["message"] = " | ".join(messages)
        elif isinstance(response.data, list):
            error_data["message"] = " | ".join(str(e) for e in response.data)
        else:
            error_data["message"] = str(response.data)

        response.data = error_data

    return response
