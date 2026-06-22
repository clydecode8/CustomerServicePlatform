package com.cust.cssystem.handler;

import java.io.IOException;
import java.util.Set;
import java.util.concurrent.CopyOnWriteArraySet;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.handler.TextWebSocketHandler;

import com.cust.cssystem.publisher.RedisMessagePublisher;
import com.fasterxml.jackson.annotation.JsonProperty;
import com.fasterxml.jackson.databind.ObjectMapper;

@Component
public class ChatWebSocketHandler extends TextWebSocketHandler {

    private final RedisMessagePublisher redisMessagePublisher;
    private final ObjectMapper objectMapper;
    private final Set<WebSocketSession> adminSessions = new CopyOnWriteArraySet<>();
    private final WebSocketSessionManager sessionManager;

    @Autowired
    public ChatWebSocketHandler(RedisMessagePublisher redisMessagePublisher, 
                               ObjectMapper objectMapper,
                               WebSocketSessionManager sessionManager) {
        this.redisMessagePublisher = redisMessagePublisher;
        this.objectMapper = objectMapper;
        this.sessionManager = sessionManager;
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage message) throws Exception {
        String receivedMessage = message.getPayload();
        MessagePayload payload = objectMapper.readValue(receivedMessage, MessagePayload.class);

        // Publish to Redis
        redisMessagePublisher.publish(receivedMessage);

        // Notify admins
        AdminNotification notification = new AdminNotification(
            payload.room(), 
            payload.username(), 
            payload.message()
        );
        
        String jsonNotification = objectMapper.writeValueAsString(notification);
        broadcastToAdmins(jsonNotification);
    }

    public void broadcastToAdmins(String message) {
        adminSessions.forEach(adminSession -> {
            synchronized (adminSession) {
                try {
                    if (adminSession.isOpen()) {
                        adminSession.sendMessage(new TextMessage(message));
                    }
                } catch (IOException e) {
                    System.err.println("Error sending message to admin: " + e.getMessage());
                }
            }
        });
    }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) throws Exception {
        if (isAdminConnection(session)) {
            adminSessions.add(session);
            System.out.println("Admin connected. Total admins: " + adminSessions.size());
        } else {
            sessionManager.addSession(session);
            System.out.println("User connected. Total users: " + sessionManager.getSessionCount());
        }
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
        if (isAdminConnection(session)) {
            adminSessions.remove(session);
            System.out.println("Admin disconnected. Remaining admins: " + adminSessions.size());
        } else {
            sessionManager.removeSession(session);
            System.out.println("User disconnected. Remaining users: " + sessionManager.getSessionCount());
        }
    }

    private boolean isAdminConnection(WebSocketSession session) {
        return session.getUri() != null 
            && session.getUri().getPath().equals("/admin/notifications");
    }

    // Record-style DTOs for Jackson
    public record MessagePayload(
        @JsonProperty("room") String room,
        @JsonProperty("username") String username,
        @JsonProperty("message") String message
    ) {}

    public record AdminNotification(
        @JsonProperty("room") String room,
        @JsonProperty("username") String username,
        @JsonProperty("message") String message
    ) {}
}