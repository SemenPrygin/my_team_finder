"""Кастомные менеджеры приложения users."""

from django.contrib.auth.models import BaseUserManager


class UserManager(BaseUserManager):
    """Кастомный менеджер: авторизация по email вместо username."""

    def create_user(self, email: str, password: str = None, **extra_fields):
        if not email:
            raise ValueError("Email обязателен")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if not extra_fields.get("is_staff"):
            raise ValueError(
                "Суперпользователь должен иметь is_staff=True"
            )
        if not extra_fields.get("is_superuser"):
            raise ValueError(
                "Суперпользователь должен иметь is_superuser=True"
            )

        extra_fields.setdefault("name", "Admin")
        extra_fields.setdefault("surname", "Admin")

        return self.create_user(email, password, **extra_fields)
