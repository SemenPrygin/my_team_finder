"""
Запусти этот скрипт для создания тестовых данных:
    docker exec -it teamfinder_web python manage.py shell < fixtures/create_test_data.py
"""

from apps.users.models import User
from apps.projects.models import Project

# Создаём тестовых пользователей
# Пароль для всех: TestPass123!

u1, _ = User.objects.get_or_create(
    email="alice@example.com",
    defaults={
        "name": "Алиса",
        "surname": "Иванова",
        "github_url": "https://github.com/alice",
        "about": "Fullstack-разработчик, люблю Python и Django.",
        "is_active": True,
    },
)
u1.set_password("TestPass123!")
u1.save()

u2, _ = User.objects.get_or_create(
    email="bob@example.com",
    defaults={
        "name": "Борис",
        "surname": "Петров",
        "github_url": "https://github.com/bob",
        "about": "Backend-разработчик, специализируюсь на Go и PostgreSQL.",
        "is_active": True,
    },
)
u2.set_password("TestPass123!")
u2.save()

u3, _ = User.objects.get_or_create(
    email="carol@example.com",
    defaults={
        "name": "Карина",
        "surname": "Смирнова",
        "about": "UI/UX дизайнер и frontend-разработчик.",
        "is_active": True,
    },
)
u3.set_password("TestPass123!")
u3.save()

# Создаём тестовые проекты
p1, _ = Project.objects.get_or_create(
    name="TaskFlow",
    defaults={
        "description": "Система управления задачами с канбан-доской. Ищем backend-разработчика и дизайнера.",
        "status": Project.Status.ACTIVE,
        "author": u1,
    },
)
p1.participants.add(u2)

p2, _ = Project.objects.get_or_create(
    name="OpenBlog",
    defaults={
        "description": "Открытая платформа для блогеров на Django. Нужны контрибьюторы!",
        "status": Project.Status.ACTIVE,
        "author": u2,
    },
)
p2.participants.add(u1, u3)

p3, _ = Project.objects.get_or_create(
    name="WeatherBot",
    defaults={
        "description": "Телеграм-бот с прогнозом погоды и уведомлениями. Проект завершён.",
        "status": Project.Status.COMPLETED,
        "author": u3,
    },
)

# Избранное
u1.favorites.add(p2)
u2.favorites.add(p1)
u3.favorites.add(p1, p2)

print("✓ Тестовые данные созданы!")
print(f"  Пользователи: {User.objects.count()}")
print(f"  Проекты: {Project.objects.count()}")
print()
print("Логины для входа (пароль для всех: TestPass123!):")
print("  alice@example.com")
print("  bob@example.com")
print("  carol@example.com")
