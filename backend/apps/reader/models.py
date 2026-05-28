from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel
from apps.library.models import Book


class ReadingProgress(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="reading_progress",
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="progress")
    # Format-specific position: EPUB CFI, PDF page, FB2/TXT char offset.
    position = models.CharField(max_length=500, blank=True)
    percent = models.FloatField(default=0)

    class Meta:
        unique_together = ("user", "book")
        ordering = ["-updated_at"]


class Bookmark(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookmarks"
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="bookmarks")
    position = models.CharField(max_length=500)
    label = models.CharField(max_length=200, blank=True)


class Highlight(TimeStampedModel):
    class Color(models.TextChoices):
        YELLOW = "yellow", "Жёлтый"
        GREEN = "green", "Зелёный"
        BLUE = "blue", "Синий"
        PINK = "pink", "Розовый"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="highlights"
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="highlights")
    # Serialized range (CFI range for EPUB, offset pair for FB2/TXT).
    range = models.CharField(max_length=500)
    text = models.TextField(blank=True)
    color = models.CharField(max_length=10, choices=Color.choices, default=Color.YELLOW)
    note = models.TextField(blank=True)


class Quote(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quotes"
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="quotes")
    text = models.TextField()
    position = models.CharField(max_length=500, blank=True)
    is_public = models.BooleanField(default=True)
    likes = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="liked_quotes", blank=True
    )

    @property
    def likes_count(self):
        return self.likes.count()
