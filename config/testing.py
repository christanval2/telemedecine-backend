"""Configuration pour les tests automatisés."""
from cameradoc.settings import *  # noqa

# Base de données SQLite en mémoire pour les tests (plus rapide)
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME":   ":memory:",
    }
}

# Désactiver les tâches async en tests
CELERY_TASK_ALWAYS_EAGER    = True
CELERY_TASK_EAGER_PROPAGATES = True

# Pas de vrai SMS/email en tests
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
SMS_BACKEND   = "test"

# Stockage local pour les médias en tests
DEFAULT_FILE_STORAGE = "django.core.files.storage.FileSystemStorage"

# Désactiver le cache Redis en tests
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
    }
}

# Mots de passe plus rapides à hasher en tests
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
