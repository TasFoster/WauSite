from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import User

from .models import Conversation, Membership, Message
from .serializers import ConversationSerializer, MessageSerializer


class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "delete"]

    def get_queryset(self):
        return (
            Conversation.objects.filter(members=self.request.user)
            .prefetch_related("members", "memberships", "messages")
            .distinct()
        )

    @action(detail=False, methods=["post"])
    def start_direct(self, request):
        other_id = request.data.get("user")
        other = get_object_or_404(User, pk=other_id)
        if other == request.user:
            return Response({"detail": "Нельзя начать диалог с собой."},
                            status=status.HTTP_400_BAD_REQUEST)
        convo, _ = Conversation.get_or_create_direct(request.user, other)
        return Response(self.get_serializer(convo).data)

    @action(detail=False, methods=["post"])
    def create_group(self, request):
        title = request.data.get("title", "")
        member_ids = request.data.get("members", [])
        convo = Conversation.objects.create(
            kind=Conversation.Kind.GROUP, title=title
        )
        Membership.objects.create(conversation=convo, user=request.user, is_admin=True)
        for uid in member_ids:
            Membership.objects.get_or_create(conversation=convo, user_id=uid)
        return Response(self.get_serializer(convo).data,
                        status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def mark_read(self, request, pk=None):
        convo = self.get_object()
        Membership.objects.filter(conversation=convo, user=request.user).update(
            last_read_at=timezone.now()
        )
        return Response({"ok": True})


class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete"]

    def get_queryset(self):
        return Message.objects.filter(
            conversation__members=self.request.user
        ).select_related("sender")

    def _check_member(self, conversation):
        if not conversation.members.filter(pk=self.request.user.pk).exists():
            raise PermissionDenied("Вы не участник этого диалога.")

    def perform_create(self, serializer):
        self._check_member(serializer.validated_data["conversation"])
        serializer.save(sender=self.request.user)

    def perform_update(self, serializer):
        if serializer.instance.sender != self.request.user:
            raise PermissionDenied()
        serializer.save(edited_at=timezone.now())

    def perform_destroy(self, instance):
        if instance.sender != self.request.user:
            raise PermissionDenied()
        instance.is_deleted = True
        instance.body = ""
        instance.save(update_fields=["is_deleted", "body"])
