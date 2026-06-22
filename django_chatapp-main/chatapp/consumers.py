# # chat/consumers.py
# from channels.generic.websocket import AsyncWebsocketConsumer
# import json
# from .models import Room, Message

# class ChatRoomConsumer(AsyncWebsocketConsumer):
#     async def connect(self):
#         self.room_name = self.scope['url_route']['kwargs']['room_name']
#         self.room_group_name = f'chat_{self.room_name}'

#         # Join room group
#         await self.channel_layer.group_add(
#             self.room_group_name,
#             self.channel_name
#         )
#         await self.accept()

#     async def disconnect(self, close_code):
#         # Leave room group
#         await self.channel_layer.group_discard(
#             self.room_group_name,
#             self.channel_name
#         )

#     async def receive(self, text_data):
#         data = json.loads(text_data)
#         message = data['message']
#         username = data['username']
#         room_name = data['room_name']

#         # Save message to database
#         room = Room.objects.get(name=room_name)
#         Message.objects.create(value=message, user=username, room=room)

#         # Broadcast message to room group
#         await self.channel_layer.group_send(
#             self.room_group_name,
#             {
#                 'type': 'chat_message',
#                 'message': message,
#                 'username': username
#             }
#         )

#         # Send notification to admin group
#         await self.channel_layer.group_send(
#             "admin_notifications",
#             {
#                 'type': 'send_notification',
#                 'content': {
#                     'type': 'new_message',
#                     'room': room_name,
#                     'message': message,
#                     'username': username
#                 }
#             }
#         )

#     async def chat_message(self, event):
#         # Send message to WebSocket
#         await self.send(text_data=json.dumps({
#             'message': event['message'],
#             'username': event['username']
#         }))

# class AdminNotificationConsumer(AsyncWebsocketConsumer):
#     async def connect(self):
#         # Add admin to notification group
#         await self.channel_layer.group_add(
#             "admin_notifications",
#             self.channel_name
#         )
#         await self.accept()

#     async def disconnect(self, close_code):
#         # Remove admin from notification group
#         await self.channel_layer.group_discard(
#             "admin_notifications",
#             self.channel_name
#         )

#     async def send_notification(self, event):
#         # Send notification to admin WebSocket
#         await self.send(text_data=json.dumps(event["content"]))
import json
from channels.generic.websocket import AsyncWebsocketConsumer

class NotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("notifications", self.channel_name)
        await self.accept()
        print("🔗 WebSocket Connected")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("notifications", self.channel_name)
        print("❌ WebSocket Disconnected")

    async def receive(self, text_data):
        # Not expecting messages from frontend, so just ignore
        pass

    async def send_notification(self, event):
        message = event["message"]
        print(f"📢 Sending message to frontend: {message}")
        await self.send(text_data=json.dumps(message))
