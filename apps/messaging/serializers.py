from rest_framework import serializers
from django.utils import timezone
from .models import Conversation, ConversationParticipant, Message
from apps.users.serializers import UserSerializer


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.SerializerMethodField()

    class Meta:
        model  = Message
        fields = ["id","conversation","sender","sender_name","type","content",
                  "file","file_name","file_size_kb","is_deleted","sent_at"]
        read_only_fields = ["id","sender","sent_at"]

    def get_sender_name(self, obj):
        return str(obj.sender.phone or obj.sender.email or f"User#{obj.sender.id}")


class ConversationParticipantSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model  = ConversationParticipant
        fields = ["id","user","joined_at","last_read_at"]


class ConversationSerializer(serializers.ModelSerializer):
    participants  = ConversationParticipantSerializer(many=True, read_only=True)
    last_message  = serializers.SerializerMethodField()
    unread_count  = serializers.SerializerMethodField()

    class Meta:
        model  = Conversation
        fields = ["id","type","participants","last_message","unread_count","created_at"]

    def get_last_message(self, obj):
        msg = obj.messages.filter(is_deleted=False).last()
        if msg:
            return {"content": msg.content, "sent_at": msg.sent_at, "type": msg.type}
        return None

    def get_unread_count(self, obj):
        user = self.context["request"].user
        participant = obj.participants.filter(user=user).first()
        if not participant or not participant.last_read_at:
            return obj.messages.count()
        return obj.messages.filter(sent_at__gt=participant.last_read_at).count()


class StartConversationSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
