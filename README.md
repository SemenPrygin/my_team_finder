# Team Finder

Веб-приложение для поиска участников в проекты и проектов для участия.

## Автор

**Семён Прыгин** — студент 2 курса, группа МО-2 РБД-2.

Контакты для связи:

- Email (учебная): saprygin@stud.kantiana.ru
- Email (личная): semik20061@gmail.com

## Стек

- Python 3.12, Django 5.2
- PostgreSQL 16
- Docker, Docker Compose
- Bootstrap 5, Pillow

## Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone <repo-url>
cd my_team_finder
```

### 2. Создать файл `.env`

Скопируй `.env.example` и заполни переменные:

```bash
cp .env.example .env
```

Содержимое `.env`:

```env
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=teamfinder
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

### 3. Запустить через Docker

```bash
docker compose up --build
```

Сайт будет доступен по адресу: http://localhost:8000

### 4. Применить миграции (если нужно)

```bash
docker exec teamfinder_web python manage.py migrate
```

### 5. Создать суперпользователя

```bash
docker exec -it teamfinder_web python manage.py createsuperuser
```

### 6. Загрузить тестовые данные

```bash
Get-Content fixtures\create_test_data.py | docker exec -i teamfinder_web python manage.py shell
```

Тестовые аккаунты (пароль для всех: `TestPass123!`):

| Email | Имя |
|---|---|
| alice@example.com | Алиса Иванова |
| bob@example.com | Борис Петров |
| carol@example.com | Карина Смирнова |

## Структура проекта

```
my_team_finder/
├── apps/
│   ├── projects/# Модели, вьюхи, формы проектов
│   └── users/# Модели, вьюхи, формы пользователей
├── fixtures/# Скрипт тестовых данных
├── templates/# HTML-шаблоны
│   ├── base.html
│   ├── projects/
│   └── users/
├── team_finder/# Настройки Django
├── docker-compose.yml
├── Dockerfile
└── manage.py
```

## Функциональность

- Регистрация и вход по email
- Список и детали проектов с поиском
- Создание и редактирование проектов (только для авторизованных)
- Вступление / выход из проекта
- Завершение проекта (только автор)
- Избранные проекты
- Список пользователей с фильтрацией по связям
- Редактирование профиля, смена пароля
- Автогенерация аватара при регистрации
- Пагинация (12 элементов на странице)

## Остановить контейнеры

```bash
docker compose down
```
