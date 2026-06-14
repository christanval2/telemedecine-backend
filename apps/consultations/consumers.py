"""
CamerDoc - WebSocket Consumer pour consultations en temps réel
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import Consultation, ConsultationMessage
from django.contrib.auth import get_user_model

User = get_user_model()


class ConsultationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.consultation_id   = self.scope['url_route']['kwargs']['consultation_id']
        self.room_group_name   = f'consultation_{self.consultation_id}'
        self.user              = self.scope['user']

        if not self.user.is_authenticated:
            await self.close()
            return

        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        await self.send(json.dumps({'type': 'connection', 'message': 'Connecté à la consultation'}))

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data    = json.loads(text_data)
        msg_type = data.get('type', 'text')

        if msg_type == 'chat_message':
            message = await self.save_message(data['content'])
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type':        'chat_message',
                    'message_id':  message.id,
                    'content':     data['content'],
                    'sender_id':   self.user.id,
                    'sender_name': f'{self.user.id}',
                    'timestamp':   str(message.sent_at),
                }
            )
        elif msg_type == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {'type': 'typing_indicator', 'user_id': self.user.id, 'is_typing': data['is_typing']}
            )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'chat_message', **event
        }))

    async def typing_indicator(self, event):
        await self.send(text_data=json.dumps({
            'type': 'typing', **event
        }))

    @database_sync_to_async
    def save_message(self, content):
        consultation = Consultation.objects.get(id=self.consultation_id)
        return ConsultationMessage.objects.create(
            consultation=consultation,
            sender=self.user,
            content=content,
            message_type='text',
        )
