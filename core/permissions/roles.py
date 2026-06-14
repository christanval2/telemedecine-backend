"""Permissions basées sur les rôles utilisateur."""
from rest_framework.permissions import BasePermission


class IsPatient(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_patient


class IsDoctor(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_doctor


class IsPharmacist(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_pharmacist


class IsAdminUser(BasePermission):
    def has_permission(self, request, view):
        return (request.user.is_authenticated and
                request.user.role.name == "admin")


class IsDoctorOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_doctor or
            request.user.role.name == "admin"
        )


class IsPatientOrDoctor(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_patient or request.user.is_doctor
        )
