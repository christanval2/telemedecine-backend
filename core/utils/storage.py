"""Utilitaires de stockage fichiers (Cloudinary)."""
import logging
import cloudinary
import cloudinary.uploader
from django.conf import settings

logger = logging.getLogger(__name__)


def upload_image(file, folder: str = "camerdoc", public_id: str = None) -> str:
    """Upload une image sur Cloudinary et retourne l'URL sécurisée."""
    try:
        options = {"folder": folder, "resource_type": "image"}
        if public_id:
            options["public_id"] = public_id
        result = cloudinary.uploader.upload(file, **options)
        return result.get("secure_url", "")
    except Exception as e:
        logger.error(f"Erreur upload Cloudinary : {e}")
        return ""


def upload_document(file, folder: str = "camerdoc/documents") -> str:
    """Upload un document (PDF, etc.) sur Cloudinary."""
    try:
        result = cloudinary.uploader.upload(
            file, folder=folder, resource_type="raw"
        )
        return result.get("secure_url", "")
    except Exception as e:
        logger.error(f"Erreur upload document : {e}")
        return ""


def delete_file(public_id: str) -> bool:
    """Supprime un fichier Cloudinary par son public_id."""
    try:
        result = cloudinary.uploader.destroy(public_id)
        return result.get("result") == "ok"
    except Exception as e:
        logger.error(f"Erreur suppression Cloudinary : {e}")
        return False
