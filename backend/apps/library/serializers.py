from django.conf import settings
from rest_framework import serializers

from apps.accounts.serializers import PublicUserSerializer

from .models import Author, Book, BookFile, Genre, Series
from .parsers import detect_format


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ("id", "name", "slug", "bio", "photo")


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ("id", "name", "slug")


class SeriesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Series
        fields = ("id", "title", "slug")


class BookFileSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookFile
        fields = ("id", "format", "file", "size")


class BookListSerializer(serializers.ModelSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    genres = GenreSerializer(many=True, read_only=True)
    formats = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = (
            "id", "title", "slug", "authors", "genres", "cover", "year",
            "language", "avg_rating", "ratings_count", "status", "formats",
        )

    def get_formats(self, obj):
        return [f.format for f in obj.files.all()]


class BookDetailSerializer(BookListSerializer):
    series = SeriesSerializer(read_only=True)
    files = BookFileSerializer(many=True, read_only=True)
    owner = PublicUserSerializer(read_only=True)

    class Meta(BookListSerializer.Meta):
        fields = BookListSerializer.Meta.fields + (
            "description", "series", "series_position", "source", "visibility",
            "owner", "files", "created_at",
        )


class BookUploadSerializer(serializers.ModelSerializer):
    file = serializers.FileField(write_only=True)

    class Meta:
        model = Book
        fields = (
            "id", "title", "description", "year", "language", "genres",
            "visibility", "file",
        )

    def validate_file(self, value):
        fmt = detect_format(value.name)
        if not fmt:
            raise serializers.ValidationError(
                "Поддерживаются только EPUB, FB2, PDF, TXT."
            )
        if value.size > settings.MAX_BOOK_UPLOAD_SIZE:
            raise serializers.ValidationError("Файл слишком большой (макс. 50 МБ).")
        self._fmt = fmt
        return value

    def create(self, validated_data):
        upload = validated_data.pop("file")
        genres = validated_data.pop("genres", [])
        request = self.context["request"]
        book = Book.objects.create(
            owner=request.user,
            source=Book.Source.USER_UPLOAD,
            status=Book.Status.PROCESSING,
            **validated_data,
        )
        if genres:
            book.genres.set(genres)
        book_file = BookFile.objects.create(
            book=book, format=self._fmt, file=upload, size=upload.size
        )
        from .services import process_book_file

        process_book_file(book_file)
        book.refresh_from_db()
        return book
