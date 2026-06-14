"""
CamerDoc — Prétraitement des images dermatologiques
"""
import numpy as np
import cv2
from ai_models.utils.image_utils import (
    load_image_from_file, resize_image, normalize, add_batch_dim
)

IMG_SIZE = 224


class SkinPreprocessor:

    def process(self, image_file) -> np.ndarray:
        """
        Pipeline optimisé pour la dermatologie :
        - Correction de l'illumination (CLAHE)
        - Suppression des reflets spéculaires
        - Resize et normalisation
        """
        img = load_image_from_file(image_file)
        img = self._correct_illumination(img)
        img = self._remove_specular_highlights(img)
        img = resize_image(img, (IMG_SIZE, IMG_SIZE))
        img = normalize(img)
        return add_batch_dim(img)

    def _correct_illumination(self, image: np.ndarray) -> np.ndarray:
        """CLAHE pour améliorer le contraste local."""
        lab   = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l     = clahe.apply(l)
        lab   = cv2.merge((l, a, b))
        return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)

    def _remove_specular_highlights(self, image: np.ndarray) -> np.ndarray:
        """Atténue les reflets lumineux sur la peau."""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        _, mask = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY)
        return cv2.inpaint(image, mask, 3, cv2.INPAINT_TELEA)
