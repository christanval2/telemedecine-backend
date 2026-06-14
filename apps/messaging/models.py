from django.db import models
from apps.users.models import User


class Conversation(models.Model):
    TYPES = [("private","Privée"),("consultation","Consultation"),("group","Groupe")]

    type            = models.CharField(max_length=20, choices=TYPES, default="private")
    consultation_id = models.IntegerField(null=True, blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "conversations"


class ConversationParticipant(models.Model):
    conversation  = models.ForeignKey(Conversation, on_delete=models.CASCADE,
                                       related_name="participants")
    user          = models.ForeignKey(User, on_delete=models.CASCADE)
    joined_at     = models.DateTimeField(auto_now_add=True)
    last_read_at  = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table        = "conversation_participants"
        unique_together = [("conversation","user")]


class Message(models.Model):
    TYPES = [("text","Texte"),("image","Image"),("file","Fichier"),
             ("audio","Audio"),("location","Localisation")]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE,
                                      related_name="messages")
    sender       = models.ForeignKey(User, on_delete=models.CASCADE)
    type         = models.CharField(max_length=20, choices=TYPES, default="text")
    content      = models.TextField(blank=True)
    file         = models.FileField(upload_to="messages/files/", null=True, blank=True)
    file_name    = models.CharField(max_length=100, blank=True)
    file_size_kb = models.IntegerField(null=True, blank=True)
    is_deleted   = models.BooleanField(default=False)
    sent_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "messages"
        ordering = ["sent_at"]

    def __str__(self):
        return f"{self.sender} → Conv#{self.conversation_id}: {self.content[:30]}"
