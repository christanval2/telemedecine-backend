from django.urls import path
from . import views

urlpatterns = [
    path("medications/",              views.MedicationListView.as_view(),       name="medication-list"),
    path("",                          views.PrescriptionListView.as_view(),      name="prescription-list"),
    path("create/",                   views.PrescriptionCreateView.as_view(),    name="prescription-create"),
    path("<int:pk>/",                 views.PrescriptionDetailView.as_view(),    name="prescription-detail"),
    path("reminders/",                views.ReminderListCreateView.as_view(),    name="reminder-list"),
    path("reminders/<int:pk>/",       views.ReminderDetailView.as_view(),        name="reminder-detail"),
    path("intake-logs/",              views.IntakeLogListView.as_view(),         name="intake-logs"),
    path("intake-logs/<int:log_id>/taken/", views.MarkMedicineTakenView.as_view(), name="mark-taken"),
]
