"""
CamerDoc Django Package.
Initialise Celery au démarrage de l'application.
"""
from .celery import app as celery_app

__all__ = ("celery_app",)
