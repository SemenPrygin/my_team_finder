from django.contrib.auth.backends import ModelBackend

from apps.users.models import User


class EmailBackend(ModelBackend):
    """Аутентификация по email вместо username."""

    def authenticate(
        self, request, username=None, password=None, **kwargs
    ):
        # Django передаёт email в поле username через authenticate()
        email = username
        if email is None:
            email = kwargs.get("email")
        if email is None or password is None:
            return None

        try:
            user = User.objects.get(email=email.strip().lower())
        except User.DoesNotExist:
            return None

        if user.check_password(password) and self.user_can_authenticate(
            user
        ):
            return user
        return None
