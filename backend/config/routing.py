"""Aggregated WebSocket URL patterns."""
from apps.messenger.routing import websocket_urlpatterns as messenger_ws
from apps.notifications.routing import websocket_urlpatterns as notifications_ws

websocket_urlpatterns = messenger_ws + notifications_ws
