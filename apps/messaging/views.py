from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import Conversation, ConversationParticipant, Message
from .serializers import (ConversationSerializer, MessageSerializer,
                           StartConversationSerializer)
from apps.users.models import User


class ConversationListView(generics.ListAPIView):
    serializer_class   = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(
            participants__user=self.request.user
        ).prefetch_related("participants","messages").order_by("-created_at")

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
        serializer.save(sender=self.request.user, conversation_id=conv_id)


class DeleteMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, pk):
        msg = get_object_or_404(Message, pk=pk, sender=request.user)
        msg.is_deleted = True
        msg.save()
        return Response(status=204)
