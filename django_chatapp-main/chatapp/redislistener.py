import json
import redis
import asyncio
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

# Connect to Redis
redis_client = redis.StrictRedis(host='redis', port=6379, db=0, decode_responses=True)

channel_layer = get_channel_layer()

async def listen_for_notifications():
    pubsub = redis_client.pubsub()
    pubsub.subscribe("notifications")  # Listen to the same channel Spring Boot is publishing to

    print("Listening for notifications...")

    for message in pubsub.listen():
        if message["type"] == "message":
            data = json.loads(message["data"])
            print(f"Redis Received: {data}")

            # Send the message to WebSocket group
            asyncio.run(channel_layer.group_send(
                "notifications",
                {
                    "type": "send_notification",
                    "message": data
                }
            ))
