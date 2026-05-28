# WauSite 📚

Форум / мессенджер для любителей книг со встроенной библиотекой и читалкой.
Backend на Django + DRF + Channels, frontend — SPA на React + TypeScript.

Полное описание архитектуры и план развития — в [CLAUDE.md](CLAUDE.md).

## Возможности

- **Аутентификация** — регистрация, JWT, профили, подписки.
- **Библиотека** — загрузка книг (EPUB / FB2 / PDF / TXT), автоизвлечение
  метаданных и обложек, каталог с фильтрами и поиском.
- **Читалка** — браузерное чтение всех 4 форматов, темы (день/сепия/ночь),
  размер шрифта, сохранение прогресса, закладки, выделения, цитаты.
- **Форум** — разделы, темы, посты (Markdown), голосование, спойлер-теги.
- **Соцфункции** — рецензии и рейтинги, полки, лента активности по подпискам.
- **Мессенджер** — личные и групповые чаты в реальном времени (WebSocket),
  индикатор «печатает», статусы прочтения.
- **Уведомления** — live через WebSocket; глобальный поиск; модерация (жалобы).

## Технологии

| | |
|---|---|
| Backend | Django 5.2, Django REST Framework, Channels (ASGI), SimpleJWT |
| Realtime | WebSocket через Daphne; channel layer — Redis (prod) / in-memory (dev) |
| БД | SQLite (dev) / PostgreSQL (prod) |
| Парсинг книг | ebooklib (EPUB), lxml (FB2), bleach (санитайзинг) |
| Frontend | React 19, TypeScript, Vite, React Router, axios, epub.js, pdf.js |

## Запуск (dev)

Нужны Python 3.12+ и Node 20+. Redis/Postgres **не требуются** для разработки.

### 1. Backend

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r backend/requirements.txt

cd backend
python manage.py migrate
python manage.py seed          # демо-данные + админ admin@wausite.local / admin12345
daphne -b 127.0.0.1 -p 8000 config.asgi:application
```

> Используйте `daphne` (а не `runserver`), чтобы работали WebSocket-чаты.
> Для чистого REST без чатов подойдёт и `python manage.py runserver`.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev          # http://127.0.0.1:5173 (проксирует /api и /ws на :8000)
```

Откройте **http://127.0.0.1:5173**.

## Тесты

```bash
cd backend
python manage.py test          # 9 интеграционных тестов API
```

## Структура

```
backend/
  config/            настройки, ASGI/WSGI, маршрутизация WebSocket
  apps/
    core/            базовые модели, JWT-middleware для WS, поиск, seed, тесты
    accounts/        пользователи, профили, подписки
    library/         книги, авторы, жанры, загрузка + парсинг
    reader/          прогресс, закладки, выделения, цитаты, выдача контента
    forum/           разделы, темы, посты, голоса
    social/          рецензии, рейтинги, полки, лента активности
    messenger/       диалоги, сообщения, WebSocket-consumer
    notifications/   уведомления + WebSocket-consumer
    moderation/      жалобы
frontend/
  src/
    api/             axios-клиент (JWT refresh), типы
    context/         AuthContext
    components/      Layout, BookCard
    pages/           каталог, книга, читалка, форум, чаты, профиль, …
```

## Production (кратко)

- Раскомментируйте в `backend/requirements.txt`: `psycopg`, `channels-redis`,
  `celery`, `gunicorn`, `django-storages`, `sentry-sdk`.
- Задайте переменные окружения (см. `backend/.env.example`): `DEBUG=False`,
  `SECRET_KEY`, `DATABASE_URL` (Postgres), `REDIS_URL`, `ALLOWED_HOSTS`.
- Запуск: Daphne/Uvicorn за Nginx; статика/медиа — на S3-совместимом хранилище.
- Длительные задачи (парсинг больших книг) вынести в Celery.
