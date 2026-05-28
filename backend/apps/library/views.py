from django.db import connection
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from apps.core.permissions import IsOwnerOrReadOnly

from .filters import BookFilter
from .models import Author, Book, Genre
from .serializers import (
    AuthorSerializer,
    BookDetailSerializer,
    BookListSerializer,
    BookUploadSerializer,
    GenreSerializer,
)


class AuthorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    lookup_field = "slug"
    search_fields = ["name"]


class GenreViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    lookup_field = "slug"
    pagination_class = None


class BookViewSet(viewsets.ModelViewSet):
    lookup_field = "slug"
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filterset_class = BookFilter
    ordering_fields = ["created_at", "year", "avg_rating", "title"]

    def get_queryset(self):
        user = self.request.user
        qs = Book.objects.prefetch_related("authors", "genres", "files")
        # Visibility: public books, or the user's own (or staff sees all).
        if user.is_authenticated:
            if user.is_staff:
                pass
            else:
                qs = qs.filter(
                    Q(visibility=Book.Visibility.PUBLIC) | Q(owner=user)
                )
        else:
            qs = qs.filter(visibility=Book.Visibility.PUBLIC)

        search = self.request.query_params.get("search")
        if search:
            qs = self._search(qs, search)
        return qs.distinct()

    def _search(self, qs, term):
        if connection.vendor == "postgresql":
            from django.contrib.postgres.search import (
                SearchQuery,
                SearchVector,
            )

            vector = SearchVector("title", weight="A") + SearchVector(
                "description", weight="B"
            )
            return qs.annotate(search=vector).filter(
                search=SearchQuery(term, config="russian")
            )
        return qs.filter(
            Q(title__icontains=term)
            | Q(description__icontains=term)
            | Q(authors__name__icontains=term)
        )

    def get_serializer_class(self):
        if self.action == "create":
            return BookUploadSerializer
        if self.action in ("list",):
            return BookListSerializer
        return BookDetailSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsAuthenticated()]
        return super().get_permissions()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        book = serializer.save()
        detail = BookDetailSerializer(book, context={"request": request})
        return Response(detail.data, status=status.HTTP_201_CREATED)
