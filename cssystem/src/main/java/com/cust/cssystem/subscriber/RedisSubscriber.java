package com.cust.cssystem.subscriber;

import org.springframework.data.redis.connection.Message;
import org.springframework.data.redis.connection.MessageListener;
import org.springframework.stereotype.Service;
import com.cust.cssystem.handler.ChatWebSocketHandler;
import com.fasterxml.jackson.databind.ObjectMapper;

@Service
public class RedisSubscriber implements MessageListener {

    private final ChatWebSocketHandler chatWebSocketHandler;
    private final ObjectMapper objectMapper;

    public RedisSubscriber(ChatWebSocketHandler chatWebSocketHandler, ObjectMapper objectMapper) {
        this.chatWebSocketHandler = chatWebSocketHandler;
        this.objectMapper = objectMapper;
    }

    @Override
    public void onMessage(Message message, byte[] pattern) {
        String receivedMessage = new String(message.getBody());
        System.out.println("🔴 Redis Received: " + receivedMessage);

        try {
            // Forward the Redis message to admin WebSocket sessions
            chatWebSocketHandler.broadcastToAdmins(receivedMessage);
        } catch(Exception e) {
            System.err.println("Error broadcasting Redis message: " + e.getMessage());
        }
    }
}
