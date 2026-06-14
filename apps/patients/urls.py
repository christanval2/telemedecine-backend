from django.urls import path
from . import views

urlpatterns = [
    path("me/",                   views.MyProfileView.as_view(),                name="patient-profile"),
    path("me/allergies/",         views.PatientAllergyListCreateView.as_view(), name="patient-allergies"),
    path("me/allergies/<int:pk>/",views.PatientAllergyDetailView.as_view(),     name="patient-allergy-detail"),
    path("me/chronic-diseases/",  views.ChronicDiseaseListCreateView.as_view(), name="patient-chronic"),
    path("me/medical-history/",   views.MedicalHistoryListCreateView.as_view(), name="patient-history"),
    path("<int:pk>/",             views.PatientDetailView.as_view(),             name="patient-detail"),
]
