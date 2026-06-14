"""
CamerDoc — Configuration Celery
Gère les tâches asynchrones : rappels médicaments, notifications, rapports.
"""
import os
from celery import Celery
from django.conf import settings

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cameradoc.settings")

app = Celery("cameradoc")

# Charger la configuration depuis Django settings (CELERY_*)
app.config_from_object("django.conf:settings", namespace="CELERY")

# Autodécouverte des tâches dans tous les modules apps/
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    """Tâche de débogage pour vérifier que Celery fonctionne."""
    print(f"Request: {self.request!r}")
    return "Celery OK"
