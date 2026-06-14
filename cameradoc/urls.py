"""
CamerDoc - URL Principal
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

API_V1 = 'api/v1/'

urlpatterns = [
    # Admin Django
    path('admin/', admin.site.urls),

    # Documentation API
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # API v1
    path(API_V1 + 'auth/',            include('apps.users.urls')),
    path(API_V1 + 'patients/',        include('apps.patients.urls')),
    path(API_V1 + 'doctors/',         include('apps.doctors.urls')),
    path(API_V1 + 'pharmacists/',     include('apps.pharmacists.urls')),
    path(API_V1 + 'consultations/',   include('apps.consultations.urls')),
    path(API_V1 + 'prescriptions/',   include('apps.prescriptions.urls')),
    path(API_V1 + 'ai/',              include('apps.ai_engine.urls')),
    path(API_V1 + 'medical-records/', include('apps.medical_records.urls')),
    path(API_V1 + 'pharmacies/',      include('apps.pharmacies.urls')),
    path(API_V1 + 'payments/',        include('apps.payments.urls')),
    path(API_V1 + 'notifications/',   include('apps.notifications.urls')),
    path(API_V1 + 'messages/',        include('apps.messaging.urls')),
    path(API_V1 + 'facilities/',      include('apps.facilities.urls')),
    path(API_V1 + 'admin/',           include('apps.administration.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


# Health check
from core.views import HealthCheckView
urlpatterns += [path("health/", HealthCheckView.as_view(), name="health-check")]
