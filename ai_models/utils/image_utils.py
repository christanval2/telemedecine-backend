"""
CamerDoc — Utilitaires de traitement d'images
Utilisé par malaria_detector, skin_analyzer et ocr_engine.
"""
import io
import numpy as np
import cv2
from PIL import Image, ImageEnhance, ImageFilter
import logging

logger = logging.getLogger(__name__)


def load_image_from_file(image_file) -> np.ndarray:
    """
    Charge une image depuis un fichier Django (InMemoryUploadedFile)
    et retourne un tableau numpy RGB.
    """
    image_file.seek(0)
    img = Image.open(io.BytesIO(image_file.read())).convert("RGB")
    return np.array(img)


def resize_image(image: np.ndarray, size: tuple) -> np.ndarray:
    """Redimensionne une image numpy (H, W, C) à la taille cible."""
    pil = Image.fromarray(image)
    pil = pil.resize(size, Image.LANCZOS)
    return np.array(pil)


def normalize(image: np.ndarray) -> np.ndarray:
    """Normalise les pixels dans [0, 1]."""
    return image.astype(np.float32) / 255.0


def add_batch_dim(image: np.ndarray) -> np.ndarray:
    """Ajoute la dimension batch : (H,W,C) → (1,H,W,C)."""
    return np.expand_dims(image, axis=0)


def preprocess_for_cnn(image_file, target_size=(224, 224)) -> np.ndarray:
    """
    Pipeline complet pour CNN :
    fichier → load → resize → normalize → batch_dim
    """
    img = load_image_from_file(image_file)
    img = resize_image(img, target_size)
    img = normalize(img)
    return add_batch_dim(img)


def enhance_microscope_image(image: np.ndarray) -> np.ndarray:
    """
    Améliore le contraste d'une image de lame microscopique
    pour la détection du paludisme.
    """
    pil = Image.fromarray(image)
    pil = ImageEnhance.Contrast(pil).enhance(1.5)
    pil = ImageEnhance.Sharpness(pil).enhance(2.0)
    pil = ImageEnhance.Brightness(pil).enhance(1.1)
    return np.array(pil)


def deskew_image(image: np.ndarray) -> np.ndarray:
    """
    Redresse une image d'ordonnance prise en biais.
    Utilisé par l'OCR engine.
    """
    gray  = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    coords = np.column_stack(np.where(thresh > 0))
    if len(coords) < 10:
        return image
    angle  = cv2.minAreaRect(coords)[-1]
    angle  = -(90 + angle) if angle < -45 else -angle
    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)
    M      = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, M, (w, h),
                             flags=cv2.INTER_CUBIC,
                             borderMode=cv2.BORDER_REPLICATE)
    return rotated


def remove_noise(image: np.ndarray) -> np.ndarray:
    """Débruite une image pour améliorer l'OCR."""
    return cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)


def adaptive_threshold(image: np.ndarray) -> np.ndarray:
    """
    Binarisation adaptive : transforme l'image en noir/blanc
    pour faciliter la lecture de texte manuscrit.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    return cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 11, 2
    )


def crop_regions(image: np.ndarray, regions: list) -> list:
    """
    Découpe des régions d'intérêt dans l'image.
    regions = [(x, y, w, h), ...]
    """
    crops = []
    for (x, y, w, h) in regions:
        crops.append(image[y:y+h, x:x+w])
    return crops


def image_to_base64(image: np.ndarray) -> str:
    """Convertit un tableau numpy en chaîne base64 PNG."""
    import base64
    pil    = Image.fromarray(image)
    buffer = io.BytesIO()
    pil.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")
