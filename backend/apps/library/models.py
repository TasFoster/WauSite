from django.conf import settings
from django.db import models
from django.utils.text import slugify

from apps.core.models import TimeStampedModel


def unique_slugify(instance, value, slug_field="slug"):
    base = slugify(value, allow_unicode=True) or "item"
    model = instance.__class__
    slug = base
    n = 1
    qs = model.objects.all()
    if instance.pk:
        qs = qs.exclude(pk=instance.pk)
    while qs.filter(**{slug_field: slug}).exists():
        n += 1
        slug = f"{base}-{n}"
    return slug


class Author(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=300, unique=True, allow_unicode=True, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="authors/", blank=True, null=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=100, unique=True, allow_unicode=True, blank=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Series(models.Model):
    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=300, unique=True, allow_unicode=True, blank=True)

    class Meta:
        verbose_name_plural = "series"
        ordering = ["title"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Book(TimeStampedModel):
    class Source(models.TextChoices):
        PUBLIC_DOMAIN = "public_domain", "Public domain"
        USER_UPLOAD = "user_upload", "User upload"

    class Visibility(models.TextChoices):
        PUBLIC = "public", "Public"
        PRIVATE = "private", "Private"

    class Status(models.TextChoices):
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    title = models.CharField(max_length=500)
    slug = models.SlugField(max_length=550, unique=True, allow_unicode=True, blank=True)
    authors = models.ManyToManyField(Author, related_name="books", blank=True)
    genres = models.ManyToManyField(Genre, related_name="books", blank=True)
    series = models.ForeignKey(
        Series, on_delete=models.SET_NULL, null=True, blank=True, related_name="books"
    )
    series_position = models.PositiveIntegerField(null=True, blank=True)

    year = models.PositiveIntegerField(null=True, blank=True)
    language = models.CharField(max_length=10, default="ru")
    description = models.TextField(blank=True)
    cover = models.ImageField(upload_to="covers/", blank=True, null=True)

    source = models.CharField(
        max_length=20, choices=Source.choices, default=Source.USER_UPLOAD
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="uploaded_books",
    )
    visibility = models.CharField(
        max_length=10, choices=Visibility.choices, default=Visibility.PRIVATE
    )
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PROCESSING
    )

    # Denormalised aggregates kept in sync by the social app.
    avg_rating = models.FloatField(default=0)
    ratings_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["visibility", "status"]),
            models.Index(fields=["language"]),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slugify(self, self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def is_visible_to(self, user):
        if self.visibility == self.Visibility.PUBLIC:
            return True
        return user.is_authenticated and (self.owner_id == user.id or user.is_staff)


class BookFile(models.Model):
    class Format(models.TextChoices):
        EPUB = "epub", "EPUB"
        FB2 = "fb2", "FB2"
        PDF = "pdf", "PDF"
        TXT = "txt", "TXT"

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="files")
    format = models.CharField(max_length=8, choices=Format.choices)
    file = models.FileField(upload_to="books/")
    size = models.PositiveBigIntegerField(default=0)
    # For FB2/TXT we cache parsed HTML to avoid re-parsing on every read.
    parsed_html = models.TextField(blank=True)

    class Meta:
        unique_together = ("book", "format")

    def __str__(self):
        return f"{self.book} [{self.format}]"
