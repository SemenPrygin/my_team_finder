"""Константы приложения users.

Длины полей модели, а также параметры генерации аватарки.
"""

from enum import StrEnum

# Пагинация
USERS_PER_PAGE = 12

# Длины полей модели User
USER_NAME_MAX_LENGTH = 124
USER_SURNAME_MAX_LENGTH = 124
USER_PHONE_MAX_LENGTH = 12
USER_ABOUT_MAX_LENGTH = 256

# Параметры генерации аватарки
AVATAR_SIZE = 200
AVATAR_FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
AVATAR_TEXT_COLOR = "#333333"


class AvatarColor(StrEnum):
    """Пастельные цвета фона для аватарок."""

    GREEN = "#A8D8A8"
    BLUE = "#A8C8E8"
    LILAC = "#D8A8D8"
    PEACH = "#F0C8A0"
    YELLOW = "#F0E0A0"
    TURQUOISE = "#A0C8D8"
    TERRACOTTA = "#D8B8A8"
    LAVENDER = "#C8A8D8"
