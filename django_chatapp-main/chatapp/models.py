from django.db import models
from datetime import datetime

# Create your models here.
class Room(models.Model):
    name = models.CharField(max_length=1000)

class Message(models.Model):
    value = models.CharField(max_length=10000)
    user = models.CharField(max_length=10000)
    room = models.CharField(max_length=100000)
    date = models.DateTimeField(default=datetime.now, blank=True)

class MessageReadStatus(models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE)
    user = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
