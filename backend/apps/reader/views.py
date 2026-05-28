from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.library.models import Book

from .models import Bookmark, Highlight, Quote, ReadingProgress
from .serializers import (
    BookmarkSerializer,
    HighlightSerializer,
    QuoteSerializer,
    ReadingProgressSerializer,
)


class _UserScopedViewSet(viewsets.ModelViewSet):
    """CRUD limited to the requesting user's own objects."""

    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ReadingProgressViewSet(_UserScopedViewSet):
    queryset = ReadingProgress.objects.select_related("book")
    serializer_class = ReadingProgressSerializer

    def create(self, request, *args, **kwargs):
        # Upsert: one progress row per (user, book).
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj, _ = ReadingProgress.objects.update_or_create(
            user=request.user,
            book=serializer.validated_data["book"],
            defaults={
                "position": serializer.validated_data.get("position", ""),
                "percent": serializer.validated_data.get("percent", 0),
            },
        )
        return Response(self.get_serializer(obj).data, status=status.HTTP_200_OK)


class BookmarkViewSet(_UserScopedViewSet):
    queryset = Bookmark.objects.all()
    serializer_class = BookmarkSerializer
    filterset_fields = ["book"]


class HighlightViewSet(_UserScopedViewSet):
    queryset = Highlight.objects.all()
    serializer_class = HighlightSerializer
    filterset_fields = ["book"]


class QuoteViewSet(viewsets.ModelViewSet):
    serializer_class = QuoteSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_fields = ["book", "user"]

    def get_queryset(self):
        qs = Quote.objects.select_related("user", "book")
        user = self.request.user
        if self.action == "list":
            # Public quotes, plus the user's own private ones.
            if user.is_authenticated:
                from django.db.models import Q

                return qs.filter(Q(is_public=True) | Q(user=user))
            return qs.filter(is_public=True)
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def like(self, request, pk=None):
        quote = self.get_object()
        if quote.likes.filter(pk=request.user.pk).exists():
            quote.likes.remove(request.user)
            liked = False
        else:
            quote.likes.add(request.user)
            liked = True
        return Response({"liked": liked, "likes_count": quote.likes_count})


class BookContentView(APIView):
    """Serve reader content for a book, enforcing visibility.

    For FB2/TXT returns cached parsed HTML. For EPUB/PDF returns the file URL
    to be rendered client-side by epub.js / pdf.js.
    """

    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request, slug):
        book = get_object_or_404(Book, slug=slug)
        if not book.is_visible_to(request.user):
            return Response(status=status.HTTP_403_FORBIDDEN)
        fmt = request.query_params.get("format")
        files = {f.format: f for f in book.files.all()}
        if not files:
            return Response(
                {"detail": "Файл книги недоступен."},
                status=status.HTTP_404_NOT_FOUND,
            )
        book_file = files.get(fmt) or next(iter(files.values()))

        payload = {"format": book_file.format, "title": book.title}
        if book_file.format in ("fb2", "txt"):
            payload["html"] = book_file.parsed_html
        else:  # epub / pdf rendered client-side
            payload["file_url"] = request.build_absolute_uri(book_file.file.url)
        return Response(payload)
