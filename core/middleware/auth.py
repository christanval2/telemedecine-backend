"""
Middleware optionnel : lit le JWT depuis un cookie HttpOnly
en plus du header Authorization (utile pour l'interface admin web).
"""
from django.utils.deprecation import MiddlewareMixin


class JWTFromCookieMiddleware(MiddlewareMixin):
    """
    Si pas de header Authorization, tente de lire le token
    depuis le cookie 'access_token'.
    """
    def process_request(self, request):
        if not request.headers.get("Authorization"):
            token = request.COOKIES.get("access_token")
            if token:
                request.META["HTTP_AUTHORIZATION"] = f"Bearer {token}"
