import io
import random

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models
from PIL import Image, ImageDraw, ImageFont

# Пастельные цвета фона для аватарок
AVATAR_COLORS = [
    "#A8D8A8",  # зелёный
    "#A8C8E8",  # голубой
    "#D8A8D8",  # лиловый
    "#F0C8A0",  # персиковый
    "#F0E0A0",  # жёлтый
    "#A0C8D8",  # бирюзовый
    "#D8B8A8",  # терракотовый
    "#C8A8D8",  # сиреневый
]


def generate_avatar(letter: str) -> ContentFile:
    """Генерирует PNG-аватарку с первой буквой имени на цветном фоне."""
    size = 200
    bg_color = random.choice(AVATAR_COLORS)
    img = Image.new("RGB", (size, size), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Системный шрифт DejaVu (установлен через fonts-dejavu-core в Dockerfile)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size=100
        )
    except OSError:
        font = ImageFont.load_default()

    letter_upper = letter.upper()

    # Точное центрирование через bounding box
    bbox = draw.textbbox((0, 0), letter_upper, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (size - text_w) / 2 - bbox[0]
    y = (size - text_h) / 2 - bbox[1]

    draw.text((x, y), letter_upper, fill="#333333", font=font)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return ContentFile(buffer.read())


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
            raise ValueError("Суперпользователь должен иметь is_staff=True")
        if not extra_fields.get("is_superuser"):
            raise ValueError("Суперпользователь должен иметь is_superuser=True")

        extra_fields.setdefault("name", "Admin")
        extra_fields.setdefault("surname", "Admin")

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Кастомная модель пользователя с авторизацией по email."""

    email = models.EmailField(unique=True, verbose_name="Email")
    name = models.CharField(max_length=124, verbose_name="Имя")
    surname = models.CharField(max_length=124, verbose_name="Фамилия")
    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        verbose_name="Аватар",
    )
    phone = models.CharField(
        max_length=12,
        blank=True,
        default="",
        verbose_name="Телефон",
    )
    github_url = models.URLField(blank=True, verbose_name="GitHub")
    about = models.TextField(max_length=256, blank=True, verbose_name="О себе")

    # Вариант 1: избранные проекты
    favorites = models.ManyToManyField(
        "projects.Project",
        blank=True,
        related_name="interested_users",
        verbose_name="Избранные проекты",
    )

    is_active = models.BooleanField(default=True, verbose_name="Активен")
    is_staff = models.BooleanField(default=False, verbose_name="Администратор")

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ["id"]
        constraints = [
            # Уникальность только для непустых номеров телефона
            models.UniqueConstraint(
                fields=["phone"],
                condition=models.Q(phone__gt=""),
                name="unique_non_empty_phone",
            )
        ]

    def __str__(self):
        return f"{self.name} {self.surname} <{self.email}>"

    def get_full_name(self):
        return f"{self.name} {self.surname}"

    def save(self, *args, **kwargs):
        """Генерируем аватарку при первом сохранении, если она не задана."""
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.avatar:
            letter = self.name[0] if self.name else self.email[0]
            avatar_content = generate_avatar(letter)
            filename = f"avatar_{self.pk}.png"
            # Сохраняем через update() — без рекурсивного вызова save()
            self.avatar.save(filename, avatar_content, save=False)
            User.objects.filter(pk=self.pk).update(avatar=self.avatar.name)
