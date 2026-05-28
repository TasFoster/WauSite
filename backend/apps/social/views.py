from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from apps.accounts.models import FollowRelation
from apps.core.permissions import IsOwnerOrReadOnly

from .models import ActivityEvent, Review, Shelf, ShelfItem
from .serializers import (
    ActivityEventSerializer,
    ReviewSerializer,
    ShelfItemSerializer,
    ShelfSerializer,
)


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.select_related("user", "book")
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filterset_fields = ["book", "user", "rating"]
    ordering_fields = ["created_at", "rating"]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ShelfViewSet(viewsets.ModelViewSet):
    serializer_class = ShelfSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Own shelves, or another user's shelves via ?user=<id>.
        user_id = self.request.query_params.get("user")
        qs = Shelf.objects.prefetch_related("items__book")
        if user_id:
            return qs.filter(user_id=user_id)
        return qs.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"])
    def add_book(self, request, pk=None):
        shelf = self.get_object()
        book_id = request.data.get("book")
        item, created = ShelfItem.objects.get_or_create(shelf=shelf, book_id=book_id)
        return Response(ShelfItemSerializer(item).data,
                        status=201 if created else 200)

    @action(detail=True, methods=["post"])
    def remove_book(self, request, pk=None):
        shelf = self.get_object()
        ShelfItem.objects.filter(shelf=shelf, book_id=request.data.get("book")).delete()
        return Response({"removed": True})


class FeedViewSet(viewsets.ReadOnlyModelViewSet):
    """Activity feed from people the user follows (plus self)."""

    serializer_class = ActivityEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        following_ids = FollowRelation.objects.filter(
            follower=self.request.user
        ).values_list("following_id", flat=True)
        actor_ids = list(following_ids) + [self.request.user.id]
        return ActivityEvent.objects.filter(
            actor_id__in=actor_ids
        ).select_related("actor", "book")
