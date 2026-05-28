from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.core.markdown import render_markdown
from apps.core.models import TimeStampedModel
from apps.library.models import Book


class Review(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews"
    )
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    body_md = models.TextField(blank=True)
    body_html = models.TextField(blank=True)

    class Meta:
        unique_together = ("user", "book")
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        self.body_html = render_markdown(self.body_md)
        super().save(*args, **kwargs)


class Shelf(TimeStampedModel):
    class Kind(models.TextChoices):
        WANT = "want", "Хочу прочитать"
        READING = "reading", "Читаю"
        READ = "read", "Прочитано"
        CUSTOM = "custom", "Своя"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="shelves"
    )
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.CUSTOM)

    class Meta:
        ordering = ["kind", "name"]

    def __str__(self):
        return f"{self.user} · {self.name}"


class ShelfItem(models.Model):
    shelf = models.ForeignKey(Shelf, on_delete=models.CASCADE, related_name="items")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="shelf_items")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("shelf", "book")
        ordering = ["-added_at"]


class ActivityEvent(TimeStampedModel):
    class Verb(models.TextChoices):
        REVIEWED = "reviewed", "написал рецензию"
        RATED = "rated", "оценил"
        SHELVED = "shelved", "добавил на полку"
        FINISHED = "finished", "дочитал"
        QUOTED = "quoted", "поделился цитатой"
        POSTED = "posted", "создал тему"

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="activity"
    )
    verb = models.CharField(max_length=12, choices=Verb.choices)
    target_type = models.ForeignKey(
        ContentType, on_delete=models.CASCADE, null=True, blank=True
    )
    target_id = models.PositiveIntegerField(null=True, blank=True)
    target = GenericForeignKey("target_type", "target_id")
    book = models.ForeignKey(
        Book, on_delete=models.CASCADE, null=True, blank=True,
        related_name="activity",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["actor", "-created_at"])]
