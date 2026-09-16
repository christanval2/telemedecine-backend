from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Q
from django.shortcuts import get_object_or_404
from .models import Conversation, ConversationParticipant, Message
from .serializers import (ConversationSerializer, MessageSerializer,
                           StartConversationSerializer)
from apps.consultations.models import Consultation, ConsultationMessage
from apps.users.models import User


class ConversationListView(generics.ListAPIView):
    serializer_class   = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(
            participants__user=self.request.user
        ).prefetch_related("participants","messages").order_by("-created_at")

    def list(self, request, *args, **kwargs):
        private_queryset = self.filter_queryset(self.get_queryset())
        private_serializer = self.get_serializer(private_queryset, many=True)
        consultation_items = self.get_consultation_conversations(request.user)
        conversations = list(private_serializer.data) + consultation_items
        conversations.sort(
            key=lambda item: (item.get("last_message") or {}).get("sent_at") or item.get("created_at") or "",
            reverse=True,
        )
        return Response(conversations)

    def get_consultation_conversations(self, user):
        consultations = Consultation.objects.filter(
            Q(patient__user=user) | Q(doctor__user=user)
        ).select_related("patient__user", "doctor__user").order_by("-created_at")
        items = []

        for consultation in consultations:
            last_message = consultation.messages.order_by("-sent_at").first()
            if not last_message:
                continue

            is_doctor = user.is_doctor
            other_name = consultation.patient.full_name or str(consultation.patient)
            if is_doctor:
                other_name = consultation.patient.full_name or str(consultation.patient)
            else:
                other_name = consultation.doctor.full_name or str(consultation.doctor)

            items.append({
                "id": f"consultation-{consultation.id}",
                "type": "consultation",
                "consultation_id": consultation.id,
                "participants": [],
                "last_message": {
                    "content": last_message.content,
                    "sent_at": last_message.sent_at.isoformat(),
                    "type": last_message.message_type,
                },
                "unread_count": 0,
                "created_at": (consultation.started_at or consultation.created_at).isoformat(),
                "other_name": other_name,
                "other_user_id": consultation.patient.user_id if is_doctor else consultation.doctor.user_id,
                "doctor_name": consultation.doctor.full_name or str(consultation.doctor),
                "patient_name": consultation.patient.full_name or str(consultation.patient),
            })

        return items

    def get_serializer_context(self):
        return {"request": self.request}


class StartConversationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = StartConversationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        other_user = get_object_or_404(User, pk=serializer.validated_data["user_id"])

        # Chercher une conversation existante entre les 2
        existing = Conversation.objects.filter(
            type="private",
            participants__user=request.user
        ).filter(participants__user=other_user).first()

        if existing:
            return Response(ConversationSerializer(
                existing, context={"request": request}).data)

        conv = Conversation.objects.create(type="private")
        ConversationParticipant.objects.bulk_create([
            ConversationParticipant(conversation=conv, user=request.user),
            ConversationParticipant(conversation=conv, user=other_user),
        ])
        return Response(ConversationSerializer(
            conv, context={"request": request}).data, status=201)


class MessageListView(generics.ListAPIView):
    serializer_class   = MessageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        conv_id = self.kwargs["conv_id"]
        get_object_or_404(ConversationParticipant,
                          conversation_id=conv_id, user=self.request.user)
        # Marquer comme lu
        ConversationParticipant.objects.filter(
            conversation_id=conv_id, user=self.request.user
        ).update(last_read_at=timezone.now())
        return Message.objects.filter(
            conversation_id=conv_id, is_deleted=False).order_by("sent_at")


class SendMessageView(generics.CreateAPIView):
    serializer_class   = MessageSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        conv_id = self.kwargs["conv_id"]
        get_object_or_404(ConversationParticipant,
                          conversation_id=conv_id, user=self.request.user)
        message = serializer.save(sender=self.request.user, conversation_id=conv_id)
        self.notify_other(message)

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


class DeleteMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        msg = get_object_or_404(Message, pk=pk, sender=request.user)
        msg.is_deleted = True
        msg.save()
        return Response(status=204)
