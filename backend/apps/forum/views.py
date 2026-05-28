from django.db.models import Count, F
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from apps.core.permissions import IsOwnerOrReadOnly

from .models import Post, Section, Thread, Vote
from .serializers import (
    PostSerializer,
    SectionSerializer,
    ThreadDetailSerializer,
    ThreadListSerializer,
)


class SectionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    lookup_field = "slug"
    pagination_class = None


class ThreadViewSet(viewsets.ModelViewSet):
    queryset = Thread.objects.select_related("author", "book").annotate(
        posts_count=Count("posts")
    )
    lookup_field = "slug"
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filterset_fields = ["section", "book"]
    search_fields = ["title"]
    ordering_fields = ["created_at", "views_count"]

    def get_serializer_class(self):
        return ThreadDetailSerializer if self.action == "retrieve" \
            else ThreadListSerializer

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        Thread.objects.filter(pk=self.get_object().pk).update(
            views_count=F("views_count") + 1
        )
        return super().retrieve(request, *args, **kwargs)


class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filterset_fields = ["thread", "parent"]

    def get_queryset(self):
        return Post.objects.select_related("author").prefetch_related("votes")

    def perform_create(self, serializer):
        thread = serializer.validated_data["thread"]
        if thread.is_locked:
            raise PermissionDenied("Тема закрыта для новых сообщений.")
        post = serializer.save(author=self.request.user)
        parent = post.parent
        if parent and parent.author != self.request.user:
            from apps.notifications.models import Notification
            from apps.notifications.services import notify

            notify(
                parent.author,
                Notification.Verb.REPLY,
                actor=self.request.user,
                text=f"{self.request.user.username} ответил вам в «{thread.title}»",
                url=f"/forum/threads/{thread.slug}",
            )

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def vote(self, request, pk=None):
        post = self.get_object()
        value = int(request.data.get("value", 0))
        if value not in (-1, 0, 1):
            return Response({"detail": "value ∈ {-1,0,1}"},
                            status=status.HTTP_400_BAD_REQUEST)
        if value == 0:
            Vote.objects.filter(post=post, user=request.user).delete()
        else:
            Vote.objects.update_or_create(
                post=post, user=request.user, defaults={"value": value}
            )
        return Response({"score": post.score})
