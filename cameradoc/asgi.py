"""
CamerDoc - Configuration ASGI (HTTP + WebSocket)
"""
import os
import django
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cameradoc.settings')
django.setup()

import apps.consultations.routing as consultation_routing
import apps.messaging.routing as messaging_routing

application = ProtocolTypeRouter({
    'http': get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(
            consultation_routing.websocket_urlpatterns +
            messaging_routing.websocket_urlpatterns
        )
    ),
})
