# 📖 WauSite

*Социальная платформа для книголюбов: форум, realtime-мессенджер и читалка книг прямо в браузере.*

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![Django 5](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/DRF-3.17-A30000?logo=django&logoColor=white)
![Channels](https://img.shields.io/badge/Channels-ASGI-44B78B?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-6-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)

WauSite объединяет три продукта в одном: **форум** для обсуждения книг, **мессенджер**
в реальном времени и **браузерную читалку** с библиотекой. Архитектура — API-first:
Django + DRF + Channels на бэкенде и отдельный React-SPA на фронтенде.

Полное описание архитектуры, моделей данных и плана развития — в [CLAUDE.md](CLAUDE.md).

## ✨ Возможности

- **Аутентификация** — регистрация, JWT (access/refresh), профили, подписки.
- **Библиотека** — загрузка книг в форматах **EPUB / FB2 / PDF / TXT**, автоизвлечение
  метаданных и обложек, каталог с фильтрами (жанр, автор, язык, формат) и поиском.
- **Читалка в браузере** — чтение всех четырёх форматов (EPUB через epub.js, PDF через
  pdf.js, FB2/TXT парсятся на бэке в HTML), темы день/сепия/ночь, размер шрифта,
  сохранение прогресса, закладки, выделения и цитаты.
- **Форум** — разделы, темы, посты (Markdown), древовидные комментарии, голосование,
  спойлер-теги, привязка темы к книге.
- **Realtime-мессенджер** — личные и групповые чаты по **WebSocket** (Django Channels),
  индикатор «печатает», статусы прочтения, история через REST + live через WS.
- **Соцфункции** — рецензии и рейтинги, полки («Хочу прочитать» / «Читаю» / «Прочитано»),
  лента активности по подпискам.
- **Уведомления и модерация** — live-уведомления через WebSocket, глобальный поиск
  (книги, посты, люди), жалобы и очередь модерации.

## 🛠 Стек

**Бэкенд**

| Слой | Технология |
|------|------------|
| API | Django 5.2, Django REST Framework, SimpleJWT |
| Realtime | Django Channels (ASGI), WebSocket через Daphne |
| Channel layer | in-memory (dev) / Redis (prod) |
| БД | SQLite (dev) / PostgreSQL (prod) |
| Парсинг книг | ebooklib (EPUB), lxml (FB2), markdown + bleach (санитайзинг), Pillow |

**Фронтенд**

| Слой | Технология |
|------|------------|
| Каркас | React 19, TypeScript, Vite |
| Маршрутизация | React Router |
| HTTP-клиент | axios (с авто-refresh JWT) |
| Читалка | epub.js, pdf.js |

## 🚀 Установка и запуск

Нужны **Python 3.12+** и **Node 20+**. Redis и PostgreSQL для разработки **не требуются**.

### Бэкенд (из `WauSite/backend`)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python manage.py migrate
python manage.py seed          # демо-данные + админ admin@wausite.local / admin12345
daphne -b 127.0.0.1 -p 8000 config.asgi:application
```

> **Важно:** для работы чатов запускайте именно `daphne` (ASGI), а не `runserver` —
> WebSocket-соединения Channels обслуживаются только через ASGI-сервер.
> Чистый REST без чатов поднимется и обычным `python manage.py runserver`.

### Фронтенд (из `WauSite/frontend`)

```powershell
npm install
npm run dev          # Vite на http://127.0.0.1:5173 (проксирует /api и /ws на :8000)
```

Откройте **http://127.0.0.1:5173**.

### Тесты

```powershell
cd backend
python manage.py test          # 9 интеграционных тестов API
```

## 📂 Структура

```
backend/
  config/              настройки, ASGI/WSGI, маршрутизация WebSocket
  apps/
    core/              базовые модели, JWT-middleware для WS, поиск, seed, тесты
    accounts/          пользователи, профили, подписки
    library/           книги, авторы, жанры, загрузка + парсинг
    reader/            прогресс, закладки, выделения, цитаты, выдача контента
    forum/             разделы, темы, посты, голоса
    social/            рецензии, рейтинги, полки, лента активности
    messenger/         диалоги, сообщения, WebSocket-consumer
    notifications/     уведомления + WebSocket-consumer
    moderation/        жалобы

frontend/
  src/
    api/               axios-клиент (JWT refresh), типы
    context/           AuthContext
    components/        Layout, BookCard
    pages/             каталог, книга, читалка, форум, чаты, профиль, …
```

## Production (кратко)

- Раскомментируйте в `backend/requirements.txt`: `psycopg`, `channels-redis`,
  `celery`, `gunicorn`, `django-storages`, `sentry-sdk`.
- Задайте переменные окружения (см. `backend/.env.example`): `DEBUG=False`,
  `SECRET_KEY`, `DATABASE_URL` (Postgres), `REDIS_URL`, `ALLOWED_HOSTS`.
- Запуск: Daphne/Uvicorn за Nginx; статика и медиа — на S3-совместимом хранилище;
  длительный парсинг больших книг вынести в Celery.

---

<sub>Учебный pet-проект. Сделано с любовью к книгам 📚</sub>
