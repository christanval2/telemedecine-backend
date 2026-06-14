"""
CamerDoc — Prétraitement des images d'ordonnances pour l'OCR
"""
import numpy as np
import cv2
from ai_models.utils.image_utils import (
    load_image_from_file, deskew_image,
    remove_noise, adaptive_threshold
)


class OCRPreprocessor:

    def process(self, image_file) -> np.ndarray:
        """
        Pipeline de prétraitement OCR :
        1. Chargement
        2. Débruitage
        3. Redressement (deskew)
        4. Binarisation adaptive
        5. Dilatation pour consolider les caractères
        """
        img = load_image_from_file(image_file)
        img = remove_noise(img)
        img = deskew_image(img)
        binary = adaptive_threshold(img)
        kernel  = np.ones((1, 1), np.uint8)
        binary  = cv2.dilate(binary, kernel, iterations=1)
        return binary

    def detect_regions(self, binary_image: np.ndarray) -> list:
        """
        Détecte les régions de texte dans l'image.
        Retourne une liste de bounding boxes (x, y, w, h).
        """
        contours, _ = cv2.findContours(
            binary_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        regions = []
        for cnt in contours:
            x, y, w, h = cv2.boundingRect(cnt)
            if w > 50 and h > 10:      # Filtrer les petits bruits
                regions.append((x, y, w, h))
        return sorted(regions, key=lambda r: (r[1], r[0]))  # Tri top→bottom, left→right
