from django.utils import timezone
from rest_framework import serializers

from apps.accounts.serializers import PublicUserSerializer

from .models import Post, Section, Thread, Vote


class SectionSerializer(serializers.ModelSerializer):
    threads_count = serializers.SerializerMethodField()

    class Meta:
        model = Section
        fields = ("id", "title", "slug", "description", "order", "threads_count")

    def get_threads_count(self, obj):
        return obj.threads.count()


class PostSerializer(serializers.ModelSerializer):
    author = PublicUserSerializer(read_only=True)
    score = serializers.IntegerField(read_only=True)
    my_vote = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ("id", "thread", "parent", "author", "body_md", "body_html",
                  "is_spoiler", "score", "my_vote", "created_at", "edited_at")
        read_only_fields = ("body_html", "edited_at")

    def get_my_vote(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return 0
        vote = next((v for v in obj.votes.all()
                     if v.user_id == request.user.id), None)
        return vote.value if vote else 0

    def update(self, instance, validated_data):
        validated_data["edited_at"] = timezone.now()
        return super().update(instance, validated_data)


class ThreadListSerializer(serializers.ModelSerializer):
    author = PublicUserSerializer(read_only=True)
    posts_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Thread
        fields = ("id", "section", "title", "slug", "author", "book",
                  "is_pinned", "is_locked", "views_count", "posts_count",
                  "created_at")


class ThreadDetailSerializer(ThreadListSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)

    class Meta(ThreadListSerializer.Meta):
        fields = ThreadListSerializer.Meta.fields + ("book_title",)
