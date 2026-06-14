"""
Conftest racine — configuration pytest globale.
"""
import os
import django

# Utiliser la config de test (SQLite en mémoire)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.testing")

def pytest_configure(config):
    django.setup()
