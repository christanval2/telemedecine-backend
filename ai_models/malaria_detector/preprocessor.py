"""
CamerDoc — Prétraitement des images de lames microscopiques
"""
import numpy as np
import io
from PIL import Image
from ai_models.utils.image_utils import (
    load_image_from_file, resize_image,
    normalize, add_batch_dim, enhance_microscope_image
)

IMG_SIZE = 224   # MobileNetV2 attend 224x224


class MalariaPreprocessor:

    def process(self, image_file) -> np.ndarray:
        """
        Pipeline complet :
        fichier → load → enhance → resize → normalize → batch
        """
        img = load_image_from_file(image_file)
        img = enhance_microscope_image(img)
        img = resize_image(img, (IMG_SIZE, IMG_SIZE))
        img = normalize(img)
        return add_batch_dim(img)

    def augment_for_training(self, image: np.ndarray) -> list[np.ndarray]:
        """
        Augmentations pour l'entraînement :
        flip horizontal, vertical, rotations légères.
        """
        from PIL import Image as PILImage
        import random
        pil = PILImage.fromarray((image * 255).astype(np.uint8))
        augmented = [image]
        # Flip horizontal
        augmented.append(normalize(np.array(pil.transpose(PILImage.FLIP_LEFT_RIGHT))))
        # Flip vertical
        augmented.append(normalize(np.array(pil.transpose(PILImage.FLIP_TOP_BOTTOM))))
        # Rotations
        for angle in [90, 180, 270]:
            rotated = pil.rotate(angle)
            augmented.append(normalize(np.array(rotated)))
        return augmented
