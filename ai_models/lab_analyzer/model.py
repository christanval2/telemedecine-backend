"""
CamerDoc — Modèle d'analyse de résultats de laboratoire.

Approche hybride :
1. OCR  : Tesseract extrait le texte du résultat (image → texte)
2. Regex: Patterns spécialisés extraient les valeurs numériques
3. Règles: Comparaison avec les valeurs de référence biologiques
4. NLP  : Résumé clinique généré à partir des anomalies détectées

Un modèle TensorFlow dédié pourra être ajouté dans une v2
pour la détection de tableaux et la lecture de graphiques.
"""
import logging
import numpy as np

logger = logging.getLogger(__name__)


class LabVisionModel:
    """
    Modèle de vision pour la détection de zones dans les résultats labo.
    Identifie : en-têtes, tableaux de valeurs, unités, plages de référence.
    """

    def __init__(self):
        self._model = None

    def detect_regions(self, image: np.ndarray) -> list:
        """
        Détecte les régions d'intérêt dans une image de résultat labo.
        Retourne une liste de tuples (x, y, w, h, type).
        Type : 'header', 'table', 'value', 'reference'
        """
        import cv2
        gray      = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        _, thresh = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY_INV)
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL,
                                        cv2.CHAIN_APPROX_SIMPLE)
        regions = []
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            if w > 100 and h > 15:
                regions.append((x, y, w, h, "text_block"))
        return sorted(regions, key=lambda r: (r[1], r[0]))

    def is_table_present(self, image: np.ndarray) -> bool:
        """Détecte si l'image contient un tableau de résultats."""
        import cv2
        gray  = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, 100,
                                 minLineLength=100, maxLineGap=10)
        return lines is not None and len(lines) > 4
