"""Configuration développement local."""
from cameradoc.settings import *  # noqa

# Base de données SQLite en dev pour éviter la dépendance à GDAL/PostGIS
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

DEBUG = True

INSTALLED_APPS += ["debug_toolbar"]  # pip install django-debug-toolbar

INTERNAL_IPS = ["127.0.0.1"]

# Emails affichés dans la console en dev
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Celery synchrone en dev (pas besoin de worker)
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

# Logs verbeux
LOGGING["root"]["level"] = "DEBUG"  # type: ignore[index]
