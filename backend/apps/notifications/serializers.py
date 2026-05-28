from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    actor = serializers.CharField(source="actor.username", read_only=True,
                                  default=None)
    verb_display = serializers.CharField(source="get_verb_display", read_only=True)

    class Meta:
        model = Notification
        fields = ("id", "actor", "verb", "verb_display", "text", "url",
                  "is_read", "created_at")
