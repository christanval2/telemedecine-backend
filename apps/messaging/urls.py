from django.urls import path
from . import views

urlpatterns = [
    path("",                             views.ConversationListView.as_view(),  name="conv-list"),
    path("start/",                       views.StartConversationView.as_view(), name="conv-start"),
    path("<int:conv_id>/messages/",      views.MessageListView.as_view(),       name="msg-list"),
    path("<int:conv_id>/send/",          views.SendMessageView.as_view(),       name="msg-send"),
    path("messages/<int:pk>/delete/",    views.DeleteMessageView.as_view(),     name="msg-delete"),
]
