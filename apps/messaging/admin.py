from django.contrib import admin
from .models import Conversation, ConversationParticipant, Message


class ParticipantInline(admin.TabularInline):
    model = ConversationParticipant
    extra = 0


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ["id", "type", "created_at"]
    list_filter  = ["type"]
    inlines      = [ParticipantInline]


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display  = ["sender", "conversation", "type", "is_deleted", "sent_at"]
    list_filter   = ["type", "is_deleted"]
    search_fields = ["sender__phone", "content"]
