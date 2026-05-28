"""Book processing pipeline.

Runs synchronously on upload in dev. In production wire `process_book` into a
Celery task (see requirements.txt) and call .delay() from the view instead.
"""
from django.core.files.base import ContentFile

from .models import Author, Book, BookFile
from .parsers import parse_book_file


def _attach_authors(book: Book, names: list[str]) -> None:
    for name in names:
        name = name.strip()
        if not name:
            continue
        author, _ = Author.objects.get_or_create(name=name)
        book.authors.add(author)


def process_book_file(book_file: BookFile) -> None:
    book = book_file.book
    try:
        meta = parse_book_file(book_file.file.path, book_file.format)
    except Exception as exc:  # parsing must never hard-fail the upload
        book.status = Book.Status.FAILED
        book.description = book.description or f"Ошибка разбора: {exc}"[:500]
        book.save(update_fields=["status", "description"])
        return

    # Only fill fields the uploader left blank.
    if not book.title and meta.get("title"):
        book.title = meta["title"]
        book.slug = ""  # regenerate on save
    if not book.description and meta.get("description"):
        book.description = meta["description"]
    if meta.get("language"):
        book.language = meta["language"]

    if meta.get("cover_bytes") and not book.cover:
        book.cover.save(
            f"cover_{book.pk}.jpg", ContentFile(meta["cover_bytes"]), save=False
        )

    if meta.get("html"):
        book_file.parsed_html = meta["html"]
        book_file.save(update_fields=["parsed_html"])

    book.status = Book.Status.READY
    book.save()

    if meta.get("authors") and not book.authors.exists():
        _attach_authors(book, meta["authors"])
