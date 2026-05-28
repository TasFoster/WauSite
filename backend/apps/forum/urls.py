from rest_framework.routers import DefaultRouter

from .views import PostViewSet, SectionViewSet, ThreadViewSet

router = DefaultRouter()
router.register("sections", SectionViewSet, basename="section")
router.register("threads", ThreadViewSet, basename="thread")
router.register("posts", PostViewSet, basename="post")

urlpatterns = router.urls
