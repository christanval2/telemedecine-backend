"""
CamerDoc — Middleware de logging des requêtes
"""
import time
import logging

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start = time.time()
        response = self.get_response(request)
        duration = round((time.time() - start) * 1000, 2)

        if not request.path.startswith("/admin/"):
            user = getattr(request, "user", None)
            uid  = user.id if user and user.is_authenticated else "anon"
            logger.info(
                f"{request.method} {request.path} "
                f"-> {response.status_code} [{duration}ms] user={uid}"
            )
        return response
