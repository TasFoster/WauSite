"""Populate the database with demo data for local development.

Usage: python manage.py seed
Idempotent — safe to run multiple times.
"""
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from apps.accounts.models import User
from apps.forum.models import Post, Section, Thread
from apps.library.models import Author, Book, BookFile, Genre
from apps.social.models import Review

GENRES = ["Классика", "Фантастика", "Детектив", "Поэзия", "Нон-фикшн", "Фэнтези"]
SECTIONS = [
    ("Обсуждения", "Общие беседы о книгах"),
    ("Рекомендации", "Что почитать?"),
    ("Книжные клубы", "Совместное чтение"),
]
SAMPLE_TEXT = (
    "Глава первая.\n\n"
    "Все счастливые семьи похожи друг на друга, каждая несчастливая "
    "семья несчастлива по-своему.\n\n"
    "Всё смешалось в доме Облонских."
)


class Command(BaseCommand):
    help = "Seed demo data (users, genres, books, forum)."

    def handle(self, *args, **options):
        admin, created = User.objects.get_or_create(
            email="admin@wausite.local",
            defaults={"username": "admin", "is_staff": True,
                      "is_superuser": True, "is_verified": True},
        )
        if created:
            admin.set_password("admin12345")
            admin.save()
            self.stdout.write("Created superuser admin@wausite.local / admin12345")

        reader, _ = User.objects.get_or_create(
            email="reader@wausite.local",
            defaults={"username": "knigolyub", "is_verified": True},
        )
        reader.set_password("reader12345")
        reader.save()

        genres = {name: Genre.objects.get_or_create(name=name)[0] for name in GENRES}
        for title, desc in SECTIONS:
            Section.objects.get_or_create(title=title, defaults={"description": desc})

        tolstoy, _ = Author.objects.get_or_create(name="Лев Толстой")
        book, created = Book.objects.get_or_create(
            title="Анна Каренина",
            defaults={
                "description": "Роман о любви и трагедии в высшем свете.",
                "language": "ru", "year": 1877,
                "source": Book.Source.PUBLIC_DOMAIN,
                "visibility": Book.Visibility.PUBLIC,
                "status": Book.Status.READY,
            },
        )
        if created:
            book.authors.add(tolstoy)
            book.genres.add(genres["Классика"])
            bf = BookFile.objects.create(
                book=book, format=BookFile.Format.TXT,
                file=ContentFile(SAMPLE_TEXT.encode("utf-8"),
                                 name="anna_karenina.txt"),
            )
            from apps.library.services import process_book_file

            process_book_file(bf)
            self.stdout.write("Created sample book 'Анна Каренина'")

        Review.objects.get_or_create(
            user=reader, book=book,
            defaults={"rating": 5, "body_md": "Великое произведение!"},
        )

        section = Section.objects.first()
        thread, t_created = Thread.objects.get_or_create(
            title="С чего начать знакомство с классикой?",
            defaults={"section": section, "author": reader,
                      "book": book},
        )
        if t_created:
            Post.objects.create(
                thread=thread, author=reader,
                body_md="Советую начать с **Анны Карениной** — затягивает.",
            )

        self.stdout.write(self.style.SUCCESS("Seed complete."))
