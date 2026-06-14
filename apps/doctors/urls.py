from django.urls import path
from . import views

urlpatterns = [
    path("",                          views.DoctorListView.as_view(),             name="doctor-list"),
    path("specialties/",              views.SpecialtyListView.as_view(),          name="specialty-list"),
    path("me/",                       views.MyDoctorProfileView.as_view(),        name="doctor-me"),
    path("me/toggle-availability/",   views.ToggleAvailabilityView.as_view(),     name="doctor-toggle"),
    path("me/availabilities/",        views.DoctorAvailabilityView.as_view(),     name="doctor-avail-me"),
    path("me/availabilities/<int:pk>/",views.DoctorAvailabilityDetailView.as_view(),name="doctor-avail-detail"),
    path("<int:pk>/",                 views.DoctorDetailView.as_view(),           name="doctor-detail"),
    path("<int:doctor_id>/availabilities/",views.DoctorAvailabilityView.as_view(),name="doctor-avail"),
]
