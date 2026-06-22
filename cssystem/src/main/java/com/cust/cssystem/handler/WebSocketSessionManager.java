package com.cust.cssystem.handler;

import java.io.IOException;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

import org.springframework.stereotype.Component;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;

@Component
public class WebSocketSessionManager {
    private final List<WebSocketSession> sessions = new CopyOnWriteArrayList<>();

    public void addSession(WebSocketSession session) {
        sessions.add(session);
        System.out.println("New WS connection. Total: " + sessions.size());
    }

    public void removeSession(WebSocketSession session) {
        sessions.remove(session);
        System.out.println("WS closed. Remaining: " + sessions.size());
    }

    public int getSessionCount() {
        return sessions.size();
    }

    public List<WebSocketSession> getSessions() {
        return sessions;
    }

    public void broadcast(String message) {
        System.out.println("Broadcasting to " + sessions.size() + " clients");
        sessions.forEach(session -> {
            try {
                if (session.isOpen()) {
                    session.sendMessage(new TextMessage(message));
                    System.out.println("Sent to client: " + message);
                }
            } catch (IOException e) {
                System.err.println("Send error: " + e.getMessage());
            }
        });
    }
}
