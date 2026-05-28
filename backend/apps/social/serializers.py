from rest_framework import serializers

from apps.accounts.serializers import PublicUserSerializer

from .models import ActivityEvent, Review, Shelf, ShelfItem


class ReviewSerializer(serializers.ModelSerializer):
    user = PublicUserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ("id", "user", "book", "rating", "body_md", "body_html",
                  "created_at")
        read_only_fields = ("body_html",)


class ShelfItemSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)
    cover = serializers.ImageField(source="book.cover", read_only=True)
    slug = serializers.CharField(source="book.slug", read_only=True)

    class Meta:
        model = ShelfItem
        fields = ("id", "book", "book_title", "cover", "slug", "added_at")


class ShelfSerializer(serializers.ModelSerializer):
    items = ShelfItemSerializer(many=True, read_only=True)
    items_count = serializers.SerializerMethodField()

    class Meta:
        model = Shelf
        fields = ("id", "name", "kind", "items_count", "items")

    def get_items_count(self, obj):
        return obj.items.count()


class ActivityEventSerializer(serializers.ModelSerializer):
    actor = PublicUserSerializer(read_only=True)
    book_title = serializers.CharField(source="book.title", read_only=True)
    book_slug = serializers.CharField(source="book.slug", read_only=True)
    verb_display = serializers.CharField(source="get_verb_display", read_only=True)

    class Meta:
        model = ActivityEvent
        fields = ("id", "actor", "verb", "verb_display", "book", "book_title",
                  "book_slug", "created_at")
