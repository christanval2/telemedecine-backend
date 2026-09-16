"""
CamerDoc - WebSocket Consumer pour consultations en temps réel
"""
import json
from urllib.parse import parse_qs
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Consultation, ConsultationMessage
from django.contrib.auth import get_user_model

User = get_user_model()


class ConsultationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.consultation_id = self.scope["url_route"]["kwargs"]["consultation_id"]
        self.room_group_name = f"consultation_{self.consultation_id}"
        self.user = await self.get_user()

        if not self.user or not self.user.is_authenticated:
            await self.close(code=4401)
            return

        if not await self.can_access_consultation():
            await self.close(code=4403)
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        await self.send(text_data=json.dumps({
            "type": "connection",
            "message": "Connecté à la consultation",
        }))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            msg_type = data.get("type", "text")

            if msg_type in ("message", "chat_message"):
                content = (data.get("content") or "").strip()
                if not content:
                    await self.send(text_data=json.dumps({
                        "type": "error",
                        "message": "Message vide.",
                    }))
                    return

                message = await self.save_message(content)
                await self.notify_other(message)
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        "type": "chat_message",
                        "id": message.id,
                        "content": message.content,
                        "sender": self.user.id,
                        "sender_id": self.user.id,
                        "sender_name": str(self.user),
                        "message_type": message.message_type,
                        "sent_at": message.sent_at.isoformat(),
                    }
                )
            elif msg_type == "typing":
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        "type": "typing_indicator",
                        "user_id": self.user.id,
                        "is_typing": bool(data.get("is_typing", False)),
                    }
                )
        except Exception as exc:
            await self.send(text_data=json.dumps({
                "type": "error",
                "message": str(exc),
            }))

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            "type": "message",
            **event,
        }))

    async def typing_indicator(self, event):
        await self.send(text_data=json.dumps({
            "type": "typing",
            **event,
        }))

    @database_sync_to_async
    def get_user(self):
        token = self.get_token_from_query()
        if token:
            try:
                from rest_framework_simplejwt.tokens import AccessToken
                from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
                payload = AccessToken(token)
                return User.objects.get(id=payload["user_id"])
            except (TokenError, InvalidToken, User.DoesNotExist, Exception):
                return None
        return self.scope.get("user")

    def get_token_from_query(self):
        query = parse_qs(self.scope.get("query_string", b"").decode())
        values = query.get("token")
        return values[0] if values else None

    @database_sync_to_async
    def can_access_consultation(self):
        if self.user.is_staff or self.user.role.name == "admin":
            return True
        if self.user.is_patient:
            return Consultation.objects.filter(
                id=self.consultation_id,
                patient__user=self.user,
            ).exists()
        if self.user.is_doctor:
            return Consultation.objects.filter(
                id=self.consultation_id,
                doctor__user=self.user,
            ).exists()
        return False

    @database_sync_to_async
    def save_message(self, content):
        consultation = Consultation.objects.get(id=self.consultation_id)
        return ConsultationMessage.objects.create(
            consultation=consultation,
            sender=self.user,
            content=content,
            message_type="text",
        )

    @database_sync_to_async
    def notify_other(self, message):
        consultation = message.consultation
        other_user = (
            consultation.patient.user
            if message.sender == consultation.doctor.user
            else consultation.doctor.user
        )
        from apps.notifications.services import NotificationService
        NotificationService().send_push(
            user=other_user,
            title="Nouveau message de consultation",
            body=message.content[:120] or "Un nouveau message a été envoyé.",
            data={"type": "new_message", "consultation_id": consultation.id},
        )
