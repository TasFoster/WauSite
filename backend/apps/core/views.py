from django.db.models import Q
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.accounts.serializers import PublicUserSerializer
from apps.forum.models import Thread
from apps.forum.serializers import ThreadListSerializer
from apps.library.models import Book
from apps.library.serializers import BookListSerializer


class GlobalSearchView(APIView):
    """Unified search across books, forum threads, and users."""

    permission_classes = [AllowAny]

    def get(self, request):
        term = request.query_params.get("q", "").strip()
        if len(term) < 2:
            return Response({"books": [], "threads": [], "users": []})

        books = Book.objects.filter(
            Q(visibility=Book.Visibility.PUBLIC),
            Q(title__icontains=term) | Q(authors__name__icontains=term),
        ).distinct()[:10]
        threads = Thread.objects.filter(title__icontains=term)[:10]
        users = User.objects.filter(
            Q(username__icontains=term) | Q(bio__icontains=term)
        )[:10]

        ctx = {"request": request}
        return Response({
            "books": BookListSerializer(books, many=True, context=ctx).data,
            "threads": ThreadListSerializer(threads, many=True, context=ctx).data,
            "users": PublicUserSerializer(users, many=True, context=ctx).data,
        })
