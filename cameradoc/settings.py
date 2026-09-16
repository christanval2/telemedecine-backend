"""
CamerDoc - Paramètres Django principaux
"""
from pathlib import Path
from datetime import timedelta
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-dev-key')
DEBUG = os.getenv('DEBUG', 'True') == 'True'
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1,192.168.111.84,10.42.4.84,10.83.44.84,testserver').split(',')

# ──────────────────────────────────────────
# APPLICATIONS
# ──────────────────────────────────────────
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # 'django.contrib.gis',          # GeoDjango pour géolocalisation
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'django_filters',
    'channels',                    # WebSocket (chat/vidéo)
    'celery',                      # Tâches asynchrones
    'django_celery_beat',          # Tâches planifiées
    'storages',                    # Cloudinary/S3
    'drf_spectacular',             # Documentation OpenAPI
    # 'django_otp',
    'phonenumber_field',
]

LOCAL_APPS = [
    'apps.users',
    'apps.patients',
    'apps.doctors',
    'apps.pharmacists',
    'apps.consultations',
    'apps.prescriptions',
    'apps.ai_engine',
    'apps.medical_records',
    'apps.pharmacies',
    'apps.payments',
    'apps.notifications',
    'apps.messaging',
    'apps.facilities',
    'apps.administration',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ──────────────────────────────────────────
# MIDDLEWARE
# ──────────────────────────────────────────
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'core.middleware.logging.RequestLoggingMiddleware',
    'core.middleware.language.LanguageMiddleware',
]

# Ajoute ceci dans settings.py après MIDDLEWARE

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

ROOT_URLCONF = 'cameradoc.urls'
WSGI_APPLICATION = 'cameradoc.wsgi.application'
ASGI_APPLICATION = 'cameradoc.asgi.application'

# ──────────────────────────────────────────
# BASE DE DONNÉES
# ──────────────────────────────────────────
DATABASES = {
    'default': {
        "ENGINE": "django.db.backends.postgresql",
        'NAME': os.getenv('DB_NAME', 'cameradoc_db'),
        'USER': os.getenv('DB_USER', 'postgres'),
        'PASSWORD': os.getenv('DB_PASSWORD', 'password'),
        'HOST': os.getenv('DB_HOST', 'localhost'),
        'PORT': os.getenv('DB_PORT', '5432'),
        'CONN_MAX_AGE': 60,
    }
}

# ──────────────────────────────────────────
# AUTHENTIFICATION
# ──────────────────────────────────────────
AUTH_USER_MODEL = 'users.User'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
    'DEFAULT_PAGINATION_CLASS': 'core.pagination.custom.StandardPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle',
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day',
        'auth': '10/minute',
        'ai': '50/hour',
    },
    'EXCEPTION_HANDLER': 'core.exceptions.handlers.custom_exception_handler',
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
}

# ──────────────────────────────────────────
# CACHE (Redis)
# ──────────────────────────────────────────
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.getenv('REDIS_URL', 'redis://localhost:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        'TIMEOUT': 300,
    }
}

# ──────────────────────────────────────────
# CELERY (Tâches asynchrones)
# ──────────────────────────────────────────
CELERY_BROKER_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
CELERY_RESULT_BACKEND = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Africa/Douala'

CELERY_BEAT_SCHEDULE = {
    'send-medication-reminders': {
        'task': 'apps.prescriptions.tasks.send_medication_reminders',
        'schedule': 60.0,  # Toutes les minutes
    },
    'check-appointment-reminders': {
        'task': 'apps.consultations.tasks.send_appointment_reminders',
        'schedule': 300.0,  # Toutes les 5 minutes
    },
    'cleanup-expired-otps': {
        'task': 'apps.users.tasks.cleanup_expired_otps',
        'schedule': 3600.0,  # Toutes les heures
    },
    'generate-daily-reports': {
        'task': 'apps.administration.tasks.generate_daily_report',
        'schedule': 86400.0,  # Tous les jours
    },
}

# ──────────────────────────────────────────
# CHANNELS (WebSocket)
# ──────────────────────────────────────────
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [os.getenv('REDIS_URL', 'redis://localhost:6379/2')],
        },
    },
}

# ──────────────────────────────────────────
# STOCKAGE FICHIERS
# ──────────────────────────────────────────
cloudinary_key = os.getenv('CLOUDINARY_API_KEY')
if os.getenv('CLOUDINARY_CLOUD_NAME') and cloudinary_key and os.getenv('CLOUDINARY_API_SECRET') and cloudinary_key != 'dev':
    DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'
    CLOUDINARY_STORAGE = {
        'CLOUD_NAME': os.getenv('CLOUDINARY_CLOUD_NAME'),
        'API_KEY': os.getenv('CLOUDINARY_API_KEY'),
        'API_SECRET': os.getenv('CLOUDINARY_API_SECRET'),
    }
else:
    DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# ──────────────────────────────────────────
# EMAIL
# ──────────────────────────────────────────
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
EMAIL_PORT = int(os.getenv('EMAIL_PORT', 587))
EMAIL_USE_TLS = True
EMAIL_HOST_USER = os.getenv('EMAIL_HOST_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER

# ──────────────────────────────────────────
# SMS (Twilio / Orange API)
# ──────────────────────────────────────────
SMS_BACKEND = os.getenv('SMS_BACKEND', 'twilio')  # twilio | orange
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')
ORANGE_SMS_API_KEY = os.getenv('ORANGE_SMS_API_KEY')

# ──────────────────────────────────────────
# PAIEMENT MOBILE MONEY
# ──────────────────────────────────────────
MTN_MOMO_API_KEY = os.getenv('MTN_MOMO_API_KEY')
MTN_MOMO_USER_ID = os.getenv('MTN_MOMO_USER_ID')
MTN_MOMO_BASE_URL = os.getenv('MTN_MOMO_BASE_URL', 'https://sandbox.momodeveloper.mtn.com')
ORANGE_MONEY_API_KEY = os.getenv('ORANGE_MONEY_API_KEY')
ORANGE_MONEY_BASE_URL = os.getenv('ORANGE_MONEY_BASE_URL')

# ──────────────────────────────────────────
# IA - MODÈLES TENSORFLOW
# ──────────────────────────────────────────
AI_MODELS_DIR = BASE_DIR / 'ai_models' / 'saved_models'
SYMPTOM_CLASSIFIER_PATH = AI_MODELS_DIR / 'symptom_classifier'
MALARIA_DETECTOR_PATH = AI_MODELS_DIR / 'malaria_detector'
SKIN_ANALYZER_PATH = AI_MODELS_DIR / 'skin_analyzer'
AI_CONFIDENCE_THRESHOLD = 0.65
AI_MAX_DIAGNOSES = 5
AI_LLM_PROVIDER = os.getenv('AI_LLM_PROVIDER', 'gemini')
AI_LLM_TIMEOUT = int(os.getenv('AI_LLM_TIMEOUT', '15'))
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')
CEREBRAS_API_KEY = os.getenv('CEREBRAS_API_KEY')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.0-flash')
GROQ_MODEL = os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')
CEREBRAS_MODEL = os.getenv('CEREBRAS_MODEL', 'gpt-oss-120b')

# ──────────────────────────────────────────
# CORS
# ──────────────────────────────────────────
CORS_ALLOWED_ORIGINS = os.getenv(
    'CORS_ALLOWED_ORIGINS',
    'http://localhost:3000,http://localhost:8081'
).split(',')
CORS_ALLOW_CREDENTIALS = True

# ──────────────────────────────────────────
# FIREBASE (Push Notifications)
# ──────────────────────────────────────────
FIREBASE_CREDENTIALS_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH", "")

# ──────────────────────────────────────────
# INTERNATIONALISATION
# ──────────────────────────────────────────
LANGUAGE_CODE = 'fr-cm'
TIME_ZONE = 'Africa/Douala'
USE_I18N = True
USE_L10N = True
USE_TZ = True

LANGUAGES = [
    ('fr', 'Français'),
    ('en', 'English'),
]

# ──────────────────────────────────────────
# LOGGING
# ──────────────────────────────────────────
LOGS_DIR = BASE_DIR / 'logs'
LOGS_DIR.mkdir(exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '[{asctime}] {levelname} {name} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'console': {'class': 'logging.StreamHandler', 'formatter': 'verbose'},
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': LOGS_DIR / 'cameradoc.log',
            'maxBytes': 10485760,
            'backupCount': 5,
            'formatter': 'verbose',
        },
    },
    'root': {'handlers': ['console', 'file'], 'level': 'INFO'},
    'loggers': {
        'apps.ai_engine': {'level': 'DEBUG', 'propagate': True},
        'apps.payments': {'level': 'INFO', 'propagate': True},
    },
}

# ──────────────────────────────────────────
# SPECTACULAR (Docs API)
# ──────────────────────────────────────────
SPECTACULAR_SETTINGS = {
    'TITLE': 'CamerDoc API',
    'DESCRIPTION': 'API REST pour la plateforme de télémédecine CamerDoc',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'CONTACT': {'email': 'dev@camerdoc.cm'},
}



DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
