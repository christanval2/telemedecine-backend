from django.urls import path
from .consumers import ChatConsumer

websocket_urlpatterns = [
    path("ws/chat/<int:conv_id>/", ChatConsumer.as_asgi()),
]
