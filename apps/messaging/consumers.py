import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone


class ChatConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.conv_id   = self.scope["url_route"]["kwargs"]["conv_id"]
        self.room      = f"chat_{self.conv_id}"
        self.user      = self.scope["user"]
        if not self.user.is_authenticated:
            await self.close()
            return
        if not await self.is_participant():
            await self.close()
            return
        await self.channel_layer.group_add(self.room, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.room, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        if data.get("type") == "message":
            msg = await self.save_message(data["content"])
            await self.notify_other(msg)
            await self.channel_layer.group_send(
                self.room, {
                    "type":      "chat_message",
                    "id":        msg.id,
                    "content":   msg.content,
                    "sender_id": self.user.id,
                    "sent_at":   str(msg.sent_at),
                }
            )
        elif data.get("type") == "typing":
            await self.channel_layer.group_send(
                self.room, {
                    "type":      "typing_indicator",
                    "user_id":   self.user.id,
                    "is_typing": data.get("is_typing", False),
                }
            )

    async def chat_message(self, event):
        await self.send(json.dumps({"type": "message", **event}))

    async def typing_indicator(self, event):
        if event["user_id"] != self.user.id:
            await self.send(json.dumps({"type": "typing", **event}))

    @database_sync_to_async
    def is_participant(self):
        from .models import ConversationParticipant
        return ConversationParticipant.objects.filter(
            conversation_id=self.conv_id, user=self.user).exists()

    @database_sync_to_async
    def save_message(self, content):
        from .models import Message
        return Message.objects.create(
            conversation_id=self.conv_id,
            sender=self.user,
            content=content,
        )

    @database_sync_to_async
    def notify_other(self, message):
        from .models import ConversationParticipant
        from apps.notifications.services import NotificationService
        other = ConversationParticipant.objects.filter(
            conversation_id=message.conversation_id
        ).exclude(user=message.sender).first()
        if other:
            NotificationService().send_push(
                user=other.user,
                title="Nouveau message",
                body=message.content[:120] or "Un nouveau message a été envoyé.",
                data={"type": "new_message", "conversation_id": message.conversation_id},
            )
