from django.urls import path
from . import views

urlpatterns = [
    path("",           views.PharmacistListView.as_view(),     name="pharmacist-list"),
    path("me/",        views.MyPharmacistProfileView.as_view(), name="pharmacist-me"),
    path("<int:pk>/",  views.PharmacistDetailView.as_view(),   name="pharmacist-detail"),
]
