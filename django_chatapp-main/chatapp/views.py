from email import message
from django.shortcuts import render, redirect
from chatapp.models import MessageReadStatus, Room, Message
from django.http import HttpResponse, JsonResponse
import redis
from django.conf import settings

redis_client = redis.StrictRedis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, db=0)

# Create your views here.
def index(request):

    return render(request, 'index.html')

def room(request, room):
    username = request.GET.get('username')
    room_details = Room.objects.get(name=room)
    return render(request, 'room.html', {
        'username': username,
        'room_details': room_details,
        'room': room
    })

# def checkroom(request):
#     room = request.POST['roomname']
#     username = request.POST['username']

#     if Room.objects.filter(name=room).exists():
#         return redirect('/'+room+'/?username='+username)
#     else:
#         new_room = Room.objects.create(name=room)
#         new_room.save()
#         return redirect('/'+room+'/?username='+username)

# Auto-create room with user's name
def checkroom(request):
    username = request.POST['username']
    room_name = f"{username}'s Room"  # Auto-create room name

    if Room.objects.filter(name=room_name).exists():
        return redirect(f'/{room_name}/?username={username}')
    else:
        new_room = Room.objects.create(name=room_name)
        new_room.save()
        return redirect(f'/{room_name}/?username={username}')

# Admin view to list all rooms
def admin_room_list(request):
    rooms = Room.objects.all()  # Get all rooms
    return render(request, 'admin_roomlist.html', {'rooms': rooms})

def send(request):
    message = request.POST['message']
    room_id = request.POST['room_id']
    username = request.POST['username']

    # Save message to database
    new_message = Message.objects.create(value=message, user=username, room=room_id)
    new_message.save()

    MessageReadStatus.objects.create(message=new_message, user="Admin", is_read=False)

     # Publish message to Redis
    redis_client.publish('chat-messages', f'{{"room": "{room_id}", "username": "{username}", "message": "{message}"}}')

    # WebSocket broadcasting is handled in consumers.py
    return HttpResponse('Message sent successfully.')

def getMessages(request, room):
    room_details = Room.objects.get(name=room)

    messages = Message.objects.filter(room=room_details.id)
    return JsonResponse({"messages":list(messages.values())})

def markNotificationsAsRead(request, room_id):
    room_details = Room.objects.get(id=room_id)
    updated_count = MessageReadStatus.objects.filter(message__room=str(room_id), user="Admin", is_read=False).update(is_read=True)
    return JsonResponse({'status': 'success', 'updated': updated_count})

def admin_notification_history(request):
    messages = MessageReadStatus.objects.filter(user="Admin").exclude(message__user="Admin").select_related("message")

    data = []
    for msg in messages:
        data.append({
            "room": msg.message.room,
            "username": msg.message.user,
            "message": msg.message.value,
            "date": msg.message.date.strftime("%d-%m-%Y %H:%M:%S"),
            "is_read": msg.is_read   
        })

    return JsonResponse(data, safe=False)