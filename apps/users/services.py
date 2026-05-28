"""Вспомогательные сервисы приложения users."""

import io
import random

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

from apps.users.constants import (
    AVATAR_FONT_PATH,
    AVATAR_SIZE,
    AVATAR_TEXT_COLOR,
    AvatarColor,
)

# Размер шрифта — половина высоты холста (рассчитан от размера)
AVATAR_FONT_SIZE = AVATAR_SIZE // 2


def generate_avatar(letter: str) -> ContentFile:
    """Генерирует PNG-аватарку с первой буквой имени на фоне."""
    bg_color = random.choice(list(AvatarColor))
    img = Image.new("RGB", (AVATAR_SIZE, AVATAR_SIZE), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Системный шрифт DejaVu (ставится через fonts-dejavu-core)
    try:
        font = ImageFont.truetype(AVATAR_FONT_PATH, size=AVATAR_FONT_SIZE)
    except OSError:
        # load_default с размером доступен начиная с Pillow 10
        font = ImageFont.load_default(size=AVATAR_FONT_SIZE)

    letter_upper = letter.upper()

    # Точное центрирование через bounding box
    bbox = draw.textbbox((0, 0), letter_upper, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (AVATAR_SIZE - text_w) / 2 - bbox[0]
    y = (AVATAR_SIZE - text_h) / 2 - bbox[1]

    draw.text((x, y), letter_upper, fill=AVATAR_TEXT_COLOR, font=font)

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return ContentFile(buffer.read())
