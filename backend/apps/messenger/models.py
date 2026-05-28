from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Conversation(TimeStampedModel):
    class Kind(models.TextChoices):
        DIRECT = "direct", "Личный"
        GROUP = "group", "Групповой"

    kind = models.CharField(max_length=8, choices=Kind.choices, default=Kind.DIRECT)
    title = models.CharField(max_length=200, blank=True)
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="Membership",
        related_name="conversations",
    )

    class Meta:
        ordering = ["-updated_at"]

    @classmethod
    def get_or_create_direct(cls, user_a, user_b):
        """Find an existing 1:1 conversation between two users, or create one."""
        existing = (
            cls.objects.filter(kind=cls.Kind.DIRECT, members=user_a)
            .filter(members=user_b)
            .first()
        )
        if existing:
            return existing, False
        convo = cls.objects.create(kind=cls.Kind.DIRECT)
        Membership.objects.create(conversation=convo, user=user_a)
        Membership.objects.create(conversation=convo, user=user_b)
        return convo, True


class Membership(models.Model):
    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name="memberships"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="memberships"
    )
    joined_at = models.DateTimeField(auto_now_add=True)
    last_read_at = models.DateTimeField(null=True, blank=True)
    is_admin = models.BooleanField(default=False)

    class Meta:
        unique_together = ("conversation", "user")


class Message(TimeStampedModel):
    conversation = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name="messages"
    )
    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="messages"
    )
    body = models.TextField(blank=True)
    attachment = models.FileField(upload_to="chat/", blank=True, null=True)
    reply_to = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="replies"
    )
    edited_at = models.DateTimeField(null=True, blank=True)
    is_deleted = models.BooleanField(default=False)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["conversation", "created_at"])]
