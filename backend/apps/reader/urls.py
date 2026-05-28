from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    BookContentView,
    BookmarkViewSet,
    HighlightViewSet,
    QuoteViewSet,
    ReadingProgressViewSet,
)

router = DefaultRouter()
router.register("progress", ReadingProgressViewSet, basename="progress")
router.register("bookmarks", BookmarkViewSet, basename="bookmark")
router.register("highlights", HighlightViewSet, basename="highlight")
router.register("quotes", QuoteViewSet, basename="quote")

urlpatterns = [
    path("books/<str:slug>/content/", BookContentView.as_view(), name="content"),
] + router.urls
