from django.db.models import Avg, Count
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.library.models import Book

from .models import ActivityEvent, Review, ShelfItem


def _recompute_book_rating(book_id: int) -> None:
    stats = Review.objects.filter(book_id=book_id).aggregate(
        avg=Avg("rating"), count=Count("id")
    )
    Book.objects.filter(pk=book_id).update(
        avg_rating=round(stats["avg"] or 0, 2),
        ratings_count=stats["count"] or 0,
    )


@receiver(post_save, sender=Review)
def review_saved(sender, instance, created, **kwargs):
    _recompute_book_rating(instance.book_id)
    if created:
        ActivityEvent.objects.create(
            actor=instance.user,
            verb=ActivityEvent.Verb.REVIEWED,
            book=instance.book,
            target=instance,
        )


@receiver(post_delete, sender=Review)
def review_deleted(sender, instance, **kwargs):
    _recompute_book_rating(instance.book_id)


@receiver(post_save, sender=ShelfItem)
def shelf_item_added(sender, instance, created, **kwargs):
    if created:
        ActivityEvent.objects.create(
            actor=instance.shelf.user,
            verb=ActivityEvent.Verb.SHELVED,
            book=instance.book,
            target=instance.shelf,
        )
