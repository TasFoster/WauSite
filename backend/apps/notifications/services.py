"""Create + push notifications over the channel layer."""
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Notification


def notify(recipient, verb, *, actor=None, text="", url=""):
    if actor and actor == recipient:
        return None
    notification = Notification.objects.create(
        recipient=recipient, actor=actor, verb=verb, text=text, url=url
    )
    layer = get_channel_layer()
    if layer:
        async_to_sync(layer.group_send)(
            f"notifications_{recipient.id}",
            {
                "type": "notify",
                "notification": {
                    "id": notification.id,
                    "verb": verb,
                    "text": text or notification.get_verb_display(),
                    "url": url,
                    "actor": actor.username if actor else None,
                    "created_at": notification.created_at.isoformat(),
                },
            },
        )
    return notification
