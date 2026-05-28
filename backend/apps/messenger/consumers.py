import json

from asgiref.sync import async_to_sync
from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.utils import timezone

from .models import Conversation, Membership, Message
from .serializers import MessageSerializer


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        self.conversation_id = self.scope["url_route"]["kwargs"]["conversation_id"]
        self.group = f"chat_{self.conversation_id}"

        if not self.user.is_authenticated or not await self._is_member():
            await self.close(code=4003)
            return

        await self.channel_layer.group_add(self.group, self.channel_name)
        await self.accept()
        await self._broadcast_presence(online=True)

    async def disconnect(self, code):
        if hasattr(self, "group"):
            await self._broadcast_presence(online=False)
            await self.channel_layer.group_discard(self.group, self.channel_name)

    async def receive(self, text_data=None, bytes_data=None):
        data = json.loads(text_data or "{}")
        action = data.get("type")

        if action == "message":
            msg = await self._save_message(data.get("body", ""),
                                           data.get("reply_to"))
            await self.channel_layer.group_send(
                self.group, {"type": "chat.message", "message": msg}
            )
        elif action == "typing":
            await self.channel_layer.group_send(
                self.group,
                {"type": "chat.typing", "user": self.user.username,
                 "user_id": self.user.id},
            )
        elif action == "read":
            await self._mark_read()
            await self.channel_layer.group_send(
                self.group,
                {"type": "chat.read", "user_id": self.user.id,
                 "at": timezone.now().isoformat()},
            )

    # --- group event handlers ------------------------------------------- #
    async def chat_message(self, event):
        await self.send(text_data=json.dumps(
            {"type": "message", "message": event["message"]}
        ))

    async def chat_typing(self, event):
        if event["user_id"] != self.user.id:
            await self.send(text_data=json.dumps(
                {"type": "typing", "user": event["user"]}
            ))

    async def chat_read(self, event):
        await self.send(text_data=json.dumps(
            {"type": "read", "user_id": event["user_id"], "at": event["at"]}
        ))

    async def chat_presence(self, event):
        if event["user_id"] != self.user.id:
            await self.send(text_data=json.dumps(
                {"type": "presence", "user_id": event["user_id"],
                 "online": event["online"]}
            ))

    # --- db helpers ------------------------------------------------------ #
    @database_sync_to_async
    def _is_member(self):
        return Membership.objects.filter(
            conversation_id=self.conversation_id, user=self.user
        ).exists()

    @database_sync_to_async
    def _save_message(self, body, reply_to_id):
        msg = Message.objects.create(
            conversation_id=self.conversation_id,
            sender=self.user,
            body=body,
            reply_to_id=reply_to_id,
        )
        Conversation.objects.filter(pk=self.conversation_id).update(
            updated_at=timezone.now()
        )
        return MessageSerializer(msg).data

    @database_sync_to_async
    def _mark_read(self):
        Membership.objects.filter(
            conversation_id=self.conversation_id, user=self.user
        ).update(last_read_at=timezone.now())

    async def _broadcast_presence(self, online):
        await self.channel_layer.group_send(
            self.group,
            {"type": "chat.presence", "user_id": self.user.id, "online": online},
        )
