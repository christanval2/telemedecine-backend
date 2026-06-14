"""Permissions génériques réutilisables."""
from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """L'objet doit appartenir à l'utilisateur connecté (champ 'user')."""
    def has_object_permission(self, request, view, obj):
        return getattr(obj, "user", None) == request.user


class IsVerifiedDoctor(BasePermission):
    """Médecin connecté ET vérifié par l'admin."""
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if not request.user.is_doctor:
            return False
        try:
            return request.user.doctor_profile.is_verified
        except Exception:
            return False


class ReadOnly(BasePermission):
    """Lecture seule (GET, HEAD, OPTIONS)."""
    def has_permission(self, request, view):
        return request.method in ("GET", "HEAD", "OPTIONS")
