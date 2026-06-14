from django.urls import path
from . import views

urlpatterns = [
    path("",                          views.NotificationListView.as_view(),  name="notif-list"),
    path("unread-count/",             views.UnreadCountView.as_view(),        name="notif-unread"),
    path("<int:pk>/read/",            views.MarkReadView.as_view(),           name="notif-read"),
    path("mark-all-read/",            views.MarkAllReadView.as_view(),        name="notif-all-read"),
    path("push-token/",               views.RegisterPushTokenView.as_view(),  name="push-token"),
    path("epidemic-alerts/",          views.EpidemicAlertListView.as_view(),  name="epidemic-alerts"),
]
