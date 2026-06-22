from django.http import HttpResponseNotFound
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('<str:room>/', views.room, name='room'),
    path('checkroom', views.checkroom, name='checkroom'),
    path('send', views.send, name='send'),
    path('getMessages/<str:room>/', views.getMessages, name='getMessages'),
    path('custom/rooms/', views.admin_room_list, name='admin_room_list'),
    path('favicon.ico/', lambda request: HttpResponseNotFound()),
    path('notifications/mark-read/<int:room_id>/', views.markNotificationsAsRead, name='markNotificationsAsRead'),
    path('notifications/history/', views.admin_notification_history, name='admin_notification_history'),
]
