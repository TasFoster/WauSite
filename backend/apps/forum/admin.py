from django.contrib import admin

from .models import Post, Section, Thread, Vote


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ("title", "order")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = ("title", "section", "author", "is_pinned", "is_locked",
                    "created_at")
    list_filter = ("is_pinned", "is_locked", "section")
    search_fields = ("title",)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("thread", "author", "is_spoiler", "created_at")
    search_fields = ("body_md",)


admin.site.register(Vote)
