"""
CamerDoc — Middleware de langue (Accept-Language header)
"""
from django.utils import translation


class LanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        lang = request.headers.get("Accept-Language", "fr")[:2]
        if lang in ("fr","en"):
            translation.activate(lang)
            request.LANGUAGE_CODE = lang
        return self.get_response(request)
