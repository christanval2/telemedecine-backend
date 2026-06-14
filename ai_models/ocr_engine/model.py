"""
CamerDoc — Configuration du moteur OCR (Tesseract)
Ce fichier centralise la configuration Tesseract et le chemin
vers les données de langue.
"""
import os
import logging
import pytesseract

logger = logging.getLogger(__name__)

# Chemin Tesseract selon l'OS
TESSERACT_PATHS = {
    "linux":  "/usr/bin/tesseract",
    "darwin": "/usr/local/bin/tesseract",  # macOS Homebrew
    "win32":  r"C:\Program Files\Tesseract-OCR\tesseract.exe",
}

def configure_tesseract():
    """Configure automatiquement le chemin Tesseract selon la plateforme."""
    import sys
    platform = sys.platform
    path = TESSERACT_PATHS.get(platform, TESSERACT_PATHS["linux"])
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        logger.info(f"Tesseract configuré : {path}")
    else:
        logger.warning(f"Tesseract non trouvé à {path}. Utilisation du PATH système.")


# Configurations OCR spécialisées
CONFIGS = {
    # Texte manuscrit (ordonnances)
    "handwritten": "--oem 3 --psm 6 -l fra+eng",
    # Documents imprimés (résultats labo)
    "printed":     "--oem 3 --psm 6 -l fra+eng",
    # Chiffres uniquement (valeurs numériques)
    "digits_only": "--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789.,",
    # Colonne de texte unique
    "single_col":  "--oem 3 --psm 4 -l fra+eng",
}

configure_tesseract()
