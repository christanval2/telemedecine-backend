from django.urls import path
from . import views

urlpatterns = [
    path("",           views.FacilityListView.as_view(),    name="facility-list"),
    path("nearby/",    views.NearbyFacilitiesView.as_view(), name="facility-nearby"),
    path("<int:pk>/",  views.FacilityDetailView.as_view(),  name="facility-detail"),
]
