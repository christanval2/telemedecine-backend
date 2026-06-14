from django.urls import path
from . import views

urlpatterns = [
    path("vital-signs/",       views.VitalSignListCreateView.as_view(),       name="vital-signs"),
    path("vaccinations/",      views.VaccinationListCreateView.as_view(),      name="vaccinations"),
    path("surgeries/",         views.SurgeryListCreateView.as_view(),          name="surgeries"),
    path("hospitalizations/",  views.HospitalizationListCreateView.as_view(),  name="hospitalizations"),
]
