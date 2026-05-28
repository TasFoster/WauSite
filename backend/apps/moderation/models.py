from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Report(TimeStampedModel):
    class TargetType(models.TextChoices):
        POST = "post", "Сообщение форума"
        THREAD = "thread", "Тема"
        MESSAGE = "message", "Сообщение чата"
        REVIEW = "review", "Рецензия"
        USER = "user", "Пользователь"
        BOOK = "book", "Книга"

    class Status(models.TextChoices):
        OPEN = "open", "Открыта"
        RESOLVED = "resolved", "Решена"
        REJECTED = "rejected", "Отклонена"

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reports"
    )
    target_type = models.CharField(max_length=10, choices=TargetType.choices)
    target_id = models.PositiveIntegerField()
    reason = models.TextField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.OPEN
    )
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="resolved_reports",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "target_type"])]
