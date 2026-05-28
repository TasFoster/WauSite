from rest_framework import serializers

from apps.accounts.serializers import PublicUserSerializer

from .models import Bookmark, Highlight, Quote, ReadingProgress


class ReadingProgressSerializer(serializers.ModelSerializer):
    book_slug = serializers.SlugRelatedField(
        source="book", slug_field="slug", read_only=True
    )
    book_title = serializers.CharField(source="book.title", read_only=True)
    cover = serializers.ImageField(source="book.cover", read_only=True)

    class Meta:
        model = ReadingProgress
        fields = ("id", "book", "book_slug", "book_title", "cover",
                  "position", "percent", "updated_at")
        read_only_fields = ("updated_at",)


class BookmarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bookmark
        fields = ("id", "book", "position", "label", "created_at")


class HighlightSerializer(serializers.ModelSerializer):
    class Meta:
        model = Highlight
        fields = ("id", "book", "range", "text", "color", "note", "created_at")


class QuoteSerializer(serializers.ModelSerializer):
    user = PublicUserSerializer(read_only=True)
    book_title = serializers.CharField(source="book.title", read_only=True)
    likes_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Quote
        fields = ("id", "user", "book", "book_title", "text", "position",
                  "is_public", "likes_count", "created_at")
