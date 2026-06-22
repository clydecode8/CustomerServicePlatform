package com.cust.cssystem.controller;

import org.springframework.messaging.handler.annotation.MessageMapping;
import org.springframework.messaging.handler.annotation.SendTo;
import org.springframework.stereotype.Controller;

@Controller
public class AdminController {

    @MessageMapping("/admin/notifications")
    @SendTo("/admin/notifications")
    public String sendNotification(String message) {
        return message;
    }
}