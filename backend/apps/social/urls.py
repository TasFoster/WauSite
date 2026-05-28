from rest_framework.routers import DefaultRouter

from .views import FeedViewSet, ReviewViewSet, ShelfViewSet

router = DefaultRouter()
router.register("reviews", ReviewViewSet, basename="review")
router.register("shelves", ShelfViewSet, basename="shelf")
router.register("feed", FeedViewSet, basename="feed")

urlpatterns = router.urls
