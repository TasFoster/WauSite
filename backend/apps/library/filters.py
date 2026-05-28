import django_filters

from .models import Book


class BookFilter(django_filters.FilterSet):
    genre = django_filters.CharFilter(field_name="genres__slug")
    author = django_filters.CharFilter(field_name="authors__slug")
    language = django_filters.CharFilter(field_name="language")
    year_min = django_filters.NumberFilter(field_name="year", lookup_expr="gte")
    year_max = django_filters.NumberFilter(field_name="year", lookup_expr="lte")
    format = django_filters.CharFilter(field_name="files__format")

    class Meta:
        model = Book
        fields = ["genre", "author", "language", "format"]
