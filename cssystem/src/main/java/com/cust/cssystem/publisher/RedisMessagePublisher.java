package com.cust.cssystem.publisher;

import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.data.redis.listener.ChannelTopic;
import org.springframework.stereotype.Component;

@Component
public class RedisMessagePublisher {
    private final RedisTemplate<String, Object> redisTemplate;
    private final ChannelTopic topic;

    // Use constructor injection for both dependencies
    public RedisMessagePublisher(
        RedisTemplate<String, Object> redisTemplate,
        ChannelTopic chatTopic // Matches the bean name from RedisConfig
    ){
        this.redisTemplate = redisTemplate;
        this.topic = chatTopic;
    }

    public void publish(String message) {
        // Publish to the configured topic
        redisTemplate.convertAndSend(topic.getTopic(), message);
    }
}