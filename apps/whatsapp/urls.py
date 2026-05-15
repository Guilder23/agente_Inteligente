from django.urls import path

from . import views

urlpatterns = [
    path("", views.sender_page, name="sender_page"),
    path("api/send/", views.send_message_api, name="send_message_api"),
    path("api/send-media/", views.send_media_api, name="send_media_api"),
]
