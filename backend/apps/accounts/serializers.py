from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import FollowRelation

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "email", "username", "password")

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    followers_count = serializers.IntegerField(read_only=True)
    following_count = serializers.IntegerField(read_only=True)
    is_following = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "avatar",
            "bio",
            "reading_goal",
            "is_private",
            "is_verified",
            "date_joined",
            "followers_count",
            "following_count",
            "is_following",
        )
        read_only_fields = ("email", "is_verified", "date_joined")

    def get_is_following(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return False
        return FollowRelation.objects.filter(
            follower=request.user, following=obj
        ).exists()


class PublicUserSerializer(serializers.ModelSerializer):
    """Trimmed representation used when embedding a user elsewhere."""

    class Meta:
        model = User
        fields = ("id", "username", "avatar", "is_verified")
