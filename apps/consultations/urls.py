from django.urls import path
from . import views

urlpatterns = [
    path("appointments/",                      views.AppointmentListView.as_view(),      name="appt-list"),
    path("appointments/create/",               views.AppointmentCreateView.as_view(),    name="appt-create"),
    path("appointments/<int:pk>/",             views.AppointmentDetailView.as_view(),    name="appt-detail"),
    path("appointments/<int:pk>/cancel/",      views.CancelAppointmentView.as_view(),    name="appt-cancel"),
    path("appointments/<int:appt_id>/start/",  views.ConsultationStartView.as_view(),    name="consult-start"),
    path("<int:pk>/",                          views.ConsultationDetailView.as_view(),   name="consult-detail"),
    path("<int:pk>/end/",                      views.ConsultationEndView.as_view(),      name="consult-end"),
    path("<int:pk>/messages/",                 views.SendMessageView.as_view(),          name="consult-msg"),
    path("history/",                           views.ConsultationHistoryView.as_view(),  name="consult-history"),
    path("reviews/",                           views.DoctorReviewCreateView.as_view(),   name="review-create"),
    path("reviews/doctor/<int:doctor_id>/",    views.DoctorReviewListView.as_view(),     name="review-list"),
]
