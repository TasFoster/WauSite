from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import FollowRelation
from .serializers import RegisterSerializer, UserSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    lookup_field = "username"
    search_fields = ["username", "bio"]

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def follow(self, request, username=None):
        target = self.get_object()
        if target == request.user:
            return Response(
                {"detail": "Нельзя подписаться на себя."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        _, created = FollowRelation.objects.get_or_create(
            follower=request.user, following=target
        )
        if created:
            from apps.notifications.services import notify
            from apps.notifications.models import Notification

            notify(
                target,
                Notification.Verb.FOLLOW,
                actor=request.user,
                text=f"{request.user.username} подписался на вас",
                url=f"/users/{request.user.username}",
            )
        return Response({"following": True})

    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated])
    def unfollow(self, request, username=None):
        target = self.get_object()
        FollowRelation.objects.filter(
            follower=request.user, following=target
        ).delete()
        return Response({"following": False})

    @action(detail=True, methods=["get"])
    def followers(self, request, username=None):
        target = self.get_object()
        users = User.objects.filter(following__following=target)
        page = self.paginate_queryset(users)
        ser = UserSerializer(page, many=True, context={"request": request})
        return self.get_paginated_response(ser.data)

    @action(detail=True, methods=["get"])
    def following(self, request, username=None):
        target = self.get_object()
        users = User.objects.filter(followers__follower=target)
        page = self.paginate_queryset(users)
        ser = UserSerializer(page, many=True, context={"request": request})
        return self.get_paginated_response(ser.data)
