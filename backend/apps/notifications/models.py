from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Notification(TimeStampedModel):
    class Verb(models.TextChoices):
        FOLLOW = "follow", "подписался на вас"
        REPLY = "reply", "ответил на ваше сообщение"
        MENTION = "mention", "упомянул вас"
        REVIEW_LIKE = "review_like", "оценил вашу рецензию"
        QUOTE_LIKE = "quote_like", "лайкнул вашу цитату"
        MESSAGE = "message", "написал вам"
        SYSTEM = "system", "системное уведомление"

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="notifications",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="+",
    )
    verb = models.CharField(max_length=20, choices=Verb.choices)
    text = models.CharField(max_length=255, blank=True)
    url = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["recipient", "is_read"])]
