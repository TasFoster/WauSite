from django.contrib import admin

from .models import Bookmark, Highlight, Quote, ReadingProgress


@admin.register(ReadingProgress)
class ReadingProgressAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "percent", "updated_at")
    search_fields = ("user__username", "book__title")


@admin.register(Quote)
class QuoteAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "is_public", "created_at")
    list_filter = ("is_public",)
    search_fields = ("text",)


admin.site.register(Bookmark)
admin.site.register(Highlight)
