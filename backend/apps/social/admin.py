from django.contrib import admin

from .models import ActivityEvent, Review, Shelf, ShelfItem


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "rating", "created_at")
    list_filter = ("rating",)
    search_fields = ("user__username", "book__title")


class ShelfItemInline(admin.TabularInline):
    model = ShelfItem
    extra = 0


@admin.register(Shelf)
class ShelfAdmin(admin.ModelAdmin):
    list_display = ("user", "name", "kind")
    list_filter = ("kind",)
    inlines = [ShelfItemInline]


@admin.register(ActivityEvent)
class ActivityEventAdmin(admin.ModelAdmin):
    list_display = ("actor", "verb", "book", "created_at")
    list_filter = ("verb",)
