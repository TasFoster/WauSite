# WauSite — форум/мессенджер для любителей книг

> Социальная платформа для книголюбов: форум + реал-тайм мессенджер со
> встроенной библиотекой и браузерной читалкой.

## 1. Обзор проекта

WauSite объединяет три продукта в одном:

1. **Форум** — тематические разделы, обсуждения книг, авторов, жанров, рецензии.
2. **Мессенджер** — личные и групповые чаты в реальном времени, обсуждения «здесь и сейчас».
3. **Библиотека + читалка** — каталог книг и браузерное чтение с прогрессом, закладками и заметками.

Аудитория: русскоязычное (в первую очередь) сообщество читателей. Поэтому
i18n с упором на русский язык, поддержка FB2 как популярного в рунете формата.

## 2. Технологический стек (зафиксировано)

| Слой | Технология | Зачем |
|------|------------|-------|
| Backend | **Django 5.x + Django REST Framework** | API-first архитектура под SPA |
| Реал-тайм | **Django Channels + WebSockets** | чат, статусы «онлайн/печатает», live-уведомления |
| ASGI-сервер | **Daphne** или **Uvicorn** | обслуживание WebSocket + HTTP |
| Channel layer / кэш / брокер | **Redis** | каналы Channels, кэш, брокер Celery |
| Очередь задач | **Celery + Redis** | парсинг книг, конвертация форматов, рассылки, рекомендации |
| БД | **PostgreSQL** | full-text search, надёжность; SQLite только для быстрых локальных проб |
| Хранилище файлов | локально (dev) → **S3-совместимое** (MinIO/S3, prod) | книги, обложки, аватары |
| Frontend | **SPA**: React + TypeScript + Vite *(дефолт; альтернатива — Vue 3)* | сложный UI мессенджера и читалки |
| Аутентификация | **JWT** (`djangorestframework-simplejwt`) либо session+CSRF | под SPA |
| Читалка | **epub.js** (EPUB), **pdf.js** (PDF), кастомный парсер FB2→HTML, простой рендер TXT | все 4 формата |
| Поиск | PostgreSQL FTS → при росте **Meilisearch/Elasticsearch** | поиск книг, постов, людей |

### Форматы книг (зафиксировано)
EPUB, FB2, PDF, TXT.
- **EPUB** — рендер на клиенте через `epub.js`; позиция = CFI.
- **FB2** — XML, парсим на бэке в нормализованный HTML по главам; позиция = глава + смещение.
- **PDF** — рендер через `pdf.js`; позиция = страница.
- **TXT** — пагинация на клиенте; позиция = смещение символа.

## 3. Архитектура

### Django-приложения (apps)
- `accounts` — пользователи, профили, аутентификация, настройки.
- `library` — книги, авторы, жанры/теги, серии, обложки, загрузка и парсинг.
- `reader` — прогресс чтения, закладки, выделения, заметки, цитаты.
- `forum` — разделы, темы, посты, древовидные комментарии, голоса.
- `messenger` — диалоги, групповые чаты, сообщения, WebSocket-consumers.
- `social` — рецензии, оценки, полки/коллекции, подписки, лента активности.
- `notifications` — уведомления (in-app + push/email), доставка через Channels.
- `moderation` — жалобы, баны, скрытие контента, спойлер-теги.
- `core` — общие утилиты, базовые модели, миксины, throttling.

### Сервисы (docker-compose)
`web` (ASGI), `worker` (Celery), `beat` (Celery beat), `postgres`, `redis`,
`minio` (опц.), `frontend` (Vite dev / статика на проде через Nginx).

## 4. Ключевые модели данных (черновик)

```
accounts:
  User(email, username, avatar, bio, reading_goal, is_verified, ...)
  FollowRelation(follower, following, created_at)

library:
  Author(name, slug, bio, photo)
  Genre(name, slug)              Series(title, slug)
  Book(title, slug, authors[m2m], genres[m2m], series, year, language,
       description, cover, source: PUBLIC_DOMAIN|USER_UPLOAD, owner,
       visibility: PUBLIC|PRIVATE, file, format, status: PROCESSING|READY)
  BookFile(book, format, file, size)   # несколько форматов одной книги

reader:
  ReadingProgress(user, book, position, percent, updated_at)
  Bookmark(user, book, position, label)
  Highlight(user, book, range, color, note, created_at)
  Quote(user, book, text, position, is_public)

forum:
  Section(title, slug, description, order)
  Thread(section, author, title, slug, book(opt), is_pinned, is_locked, created_at)
  Post(thread, author, body_md, parent(opt for tree), created_at, edited_at)
  Vote(post, user, value)

messenger:
  Conversation(type: DIRECT|GROUP, title, members[m2m], created_at)
  Message(conversation, sender, body, attachments, reply_to, created_at, edited, deleted)
  MessageRead(message, user, read_at)

social:
  Review(user, book, rating 1-5, body_md, created_at)
  Shelf(user, name, kind: WANT|READING|READ|CUSTOM)
  ShelfItem(shelf, book, added_at)
  ActivityEvent(actor, verb, target, created_at)   # для ленты

notifications:
  Notification(recipient, actor, verb, target, is_read, created_at)

moderation:
  Report(reporter, target_type, target_id, reason, status)
```

## 5. План разработки по фазам

### Фаза 0 — Фундамент
- [ ] `git init`, структура репозитория (`backend/`, `frontend/`, `docker/`).
- [ ] Виртуальное окружение, `pyproject`/`requirements`, базовый Django-проект.
- [ ] Настройки через `django-environ` (dev/prod split), `.env.example`.
- [ ] PostgreSQL + Redis в docker-compose, подключение Channels (ASGI).
- [ ] Каркас SPA (Vite + React + TS), прокси на API.
- [ ] CI: линтеры (ruff, mypy, eslint), прогон тестов, pre-commit.

### Фаза 1 — Аутентификация и профили
- [ ] Кастомная `User` (email-логин), регистрация, подтверждение почты.
- [ ] JWT (access/refresh) или session-auth; logout, сброс пароля.
- [ ] Профиль: аватар, био, настройки приватности, цель по чтению.
- [ ] Подписки (follow/unfollow), страница профиля в SPA.

### Фаза 2 — Библиотека и каталог
- [ ] Модели Book/Author/Genre/Series, админка, фикстуры.
- [ ] Загрузка файлов (EPUB/FB2/PDF/TXT), валидация, антивирус-проверка размера/типа.
- [ ] Celery-парсинг: извлечение метаданных, обложки, оглавления; статус PROCESSING→READY.
- [ ] Каталог: фильтры (жанр, автор, язык, формат), сортировка, пагинация, PostgreSQL FTS.
- [ ] Карточка книги: метаданные, обложка, «читать», полки, рейтинг.

### Фаза 3 — Читалка
- [ ] Эндпойнт защищённой выдачи контента книги (с учётом visibility/owner).
- [ ] EPUB через epub.js; PDF через pdf.js; FB2→HTML; TXT-пагинация.
- [ ] Сохранение/восстановление прогресса (ReadingProgress) на бэке.
- [ ] Закладки, выделения, заметки, цитаты; синхронизация между устройствами.
- [ ] Темы чтения (день/сепия/ночь), размер шрифта, интерлиньяж.

### Фаза 4 — Форум
- [ ] Разделы, темы, посты; Markdown-рендер + санитайзинг.
- [ ] Древовидные комментарии, голосование, цитирование.
- [ ] Привязка темы к книге; спойлер-теги; поиск по форуму.
- [ ] Закрепление/блокировка тем, базовые права модераторов.

### Фаза 5 — Социальные функции
- [ ] Рецензии и оценки книг; агрегированный рейтинг.
- [ ] Полки/коллекции: «Хочу прочитать» / «Читаю» / «Прочитано» / свои.
- [ ] Лента активности по подпискам (ActivityEvent).
- [ ] Публичные цитаты — отдельная лента «цитата дня».

### Фаза 6 — Мессенджер (реал-тайм)
- [ ] Channels-consumers: WebSocket-аутентификация, группы по диалогам.
- [ ] Диалоги (1:1) и групповые чаты; история через REST, live через WS.
- [ ] Статусы «онлайн/печатает», прочитано/доставлено (MessageRead).
- [ ] Вложения (файлы, обложки книг как «карточки книги» в чат), ответы, редактирование.
- [ ] Масштабирование Channels через Redis channel layer.

### Фаза 7 — Уведомления, поиск, модерация
- [ ] In-app уведомления через Channels + почта/пуш (опц. web-push).
- [ ] Глобальный поиск (книги + посты + люди); вынос в Meilisearch при росте.
- [ ] Жалобы, очередь модерации, баны, скрытие контента, rate-limiting.

### Фаза 8 — Полировка и деплой
- [ ] Тесты (pytest-django, фабрики), покрытие критичных путей; нагрузочный тест WS.
- [ ] PWA: офлайн-чтение (service worker), установка как приложение.
- [ ] i18n (ru/en), доступность (a11y), адаптив/мобайл.
- [ ] Прод-деплой: Nginx + Daphne/Uvicorn, статика/медиа на S3, бэкапы БД, мониторинг (Sentry), CI/CD.

## 6. Дополнительные идеи (бэклог)

**Чтение и вовлечённость**
- Книжные клубы с синхронным «read-along» (общий график глав + ветка обсуждения).
- Цели и вызовы по чтению (N книг за год), стрики, статистика (страниц/часов).
- Геймификация: бейджи, уровни, достижения за активность и чтение.
- Рекомендации по истории чтения и жанрам; «похожие читатели».
- Дашборд читателя: прогресс по целям, тепловая карта чтения.

**Читалка-плюс**
- Тап по слову → словарь/перевод прямо в читалке.
- Text-to-Speech (озвучка) для доступности и «аудио-режима».
- Экспорт выделений и цитат (Markdown, изображение-карточка цитаты для шаринга).
- Аудиокниги как отдельный формат (будущее).

**Социальное**
- Импорт полок из Goodreads/LiveLib.
- Виртуальные встречи/события (обсуждения по расписанию), календарь клуба.
- Подбор «соседей по вкусу» и чат-знакомства по любимым книгам.
- Лента цитат и рецензий с реакциями.

**Платформа**
- Мобильный PWA с офлайн-чтением и пуш-уведомлениями.
- Открытое API/боты для сообществ.
- Тёмная тема и кастомизация интерфейса.
- Генератор библиографических ссылок из карточки книги.

## 7. Соглашения и команды

```bash
# Backend (из backend/, venv в корне проекта: .venv/)
python manage.py migrate
python manage.py seed                              # демо-данные + админ
daphne -b 127.0.0.1 -p 8000 config.asgi:application  # HTTP + WebSocket
python manage.py runserver                         # только HTTP (без чатов)
python manage.py test                              # 9 интеграционных тестов

# Frontend (из frontend/)
npm run dev          # Vite dev на 127.0.0.1:5173 (прокси /api и /ws на :8000)
npm run build        # tsc + production-сборка
npx tsc -b           # только проверка типов

# Прод (после раскомментирования зависимостей в requirements.txt)
celery -A config worker -l info                    # фоновые задачи (парсинг)
```

Логин по умолчанию после `seed`: **admin@wausite.local / admin12345**.

**Стиль кода**
- Python: ruff (lint+format), mypy; «толстые» сервисы/селекторы, «тонкие» вьюхи.
- TypeScript: eslint + prettier; строгий режим TS.
- Коммиты: Conventional Commits (`feat:`, `fix:`, `refactor:` …).
- Тесты для критичных путей (auth, выдача контента книги, права доступа, WS).

## 8. Статус реализации и отклонения от плана

Все 9 фаз реализованы как рабочий вертикальный срез (backend + SPA, проверено
в браузере и тестами). Сознательные отклонения от исходного плана:

- **Статусы прочтения** — вместо модели `MessageRead(message, user)` используется
  `Membership.last_read_at` (на участника диалога): дешевле и достаточно для
  unread-счётчиков и галочек «прочитано».
- **Полнотекстовый поиск** — PostgreSQL FTS подключается автоматически на
  Postgres; на SQLite (dev) — fallback на `icontains`.
- **Celery** — в dev парсинг книг выполняется синхронно в `services.process_book_file`.
  Для прода обернуть в Celery-задачу и вызывать `.delay()` из вьюхи.
- **Контент книги** — EPUB/PDF рендерятся на клиенте (epub.js/pdf.js) из файла;
  FB2/TXT парсятся на бэке в HTML и кэшируются в `BookFile.parsed_html`.

## 9. Открытые вопросы (решить по ходу)

- **Авторское право** — дефолт: публичный каталог public domain + приватные
  пользовательские загрузки (расшаривание ограничено владельцем). Можно пересмотреть.
- **SPA-фреймворк** — дефолт React+TS; не финализирован, можно взять Vue 3.
- **Аутентификация** — JWT vs session+CSRF (для SPA на одном домене session часто проще/безопаснее).
- **Хостинг/бюджет** — влияет на выбор S3-провайдера и масштаб Redis/Channels.
