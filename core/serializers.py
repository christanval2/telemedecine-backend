"""Serializers de base réutilisables."""
from rest_framework import serializers


class DynamicFieldsSerializer(serializers.ModelSerializer):
    """
    Serializer qui accepte un paramètre 'fields' pour n'inclure
    que les champs demandés.
    Usage: MySerializer(instance, fields=["id", "name"])
    """
    def __init__(self, *args, **kwargs):
        fields = kwargs.pop("fields", None)
        super().__init__(*args, **kwargs)
        if fields is not None:
            allowed = set(fields)
            existing = set(self.fields)
            for fname in existing - allowed:
                self.fields.pop(fname)


class TimestampSerializer(serializers.Serializer):
    """Serializer minimal avec timestamps."""
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
