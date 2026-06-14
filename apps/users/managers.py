from django.contrib.auth.models import BaseUserManager


class UserManager(BaseUserManager):

    def create_user(self, phone=None, email=None, password=None, **extra):
        if not phone and not email:
            raise ValueError("Téléphone ou email requis.")
        if email:
            email = self.normalize_email(email)
        user = self.model(phone=phone, email=email, **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password, **extra):
        from apps.users.models import Role
        role, _ = Role.objects.get_or_create(name=Role.ADMIN)
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("is_active", True)
        extra.setdefault("is_verified", True)
        return self.create_user(phone=phone, password=password, role=role, **extra)
