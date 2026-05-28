from rest_framework import serializers

from apps.accounts.serializers import PublicUserSerializer

from .models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    sender = PublicUserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ("id", "conversation", "sender", "body", "attachment",
                  "reply_to", "edited_at", "is_deleted", "created_at")
        read_only_fields = ("sender", "edited_at", "is_deleted")


class ConversationSerializer(serializers.ModelSerializer):
    members = PublicUserSerializer(many=True, read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    display_title = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = ("id", "kind", "title", "display_title", "members",
                  "last_message", "unread_count", "updated_at")

    def get_last_message(self, obj):
        msg = obj.messages.filter(is_deleted=False).last()
        return MessageSerializer(msg).data if msg else None

    def get_unread_count(self, obj):
        user = self.context["request"].user
        membership = next(
            (m for m in obj.memberships.all() if m.user_id == user.id), None
        )
        qs = obj.messages.exclude(sender=user).filter(is_deleted=False)
        if membership and membership.last_read_at:
            qs = qs.filter(created_at__gt=membership.last_read_at)
        return qs.count()

    def get_display_title(self, obj):
        if obj.kind == Conversation.Kind.GROUP:
            return obj.title or "Группа"
        user = self.context["request"].user
        other = next((m for m in obj.members.all() if m.id != user.id), None)
        return other.username if other else "Диалог"
