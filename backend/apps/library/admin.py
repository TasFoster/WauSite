from django.contrib import admin

from .models import Author, Book, BookFile, Genre, Series


class BookFileInline(admin.TabularInline):
    model = BookFile
    extra = 0
    exclude = ("parsed_html",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "language", "source", "visibility", "status",
                    "avg_rating", "created_at")
    list_filter = ("source", "visibility", "status", "language")
    search_fields = ("title", "description")
    filter_horizontal = ("authors", "genres")
    inlines = [BookFileInline]
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Series)
class SeriesAdmin(admin.ModelAdmin):
    list_display = ("title",)
    prepopulated_fields = {"slug": ("title",)}
