"""
CamerDoc — Prédiction de pathologies cutanées
"""
import numpy as np
import logging
from django.conf import settings
from ai_models.utils.model_loader import ModelLoader
from .model import SKIN_CONDITIONS
from .preprocessor import SkinPreprocessor

logger = logging.getLogger(__name__)


class SkinPredictor:

    def __init__(self):
        self.model        = ModelLoader.load(settings.SKIN_ANALYZER_PATH)
        self.preprocessor = SkinPreprocessor()
        self.conditions   = {c["id"]: c for c in SKIN_CONDITIONS}

    def predict(self, image_file) -> dict:
        """
        Retourne la pathologie détectée et les recommandations.
        """
        img   = self.preprocessor.process(image_file)
        probs = self.model.predict(img, verbose=0)[0]

        top3_indices = np.argsort(probs)[::-1][:3]
        top_idx      = int(top3_indices[0])
        condition    = self.conditions.get(top_idx, {})

        results = []
        for idx in top3_indices:
            prob = float(probs[idx])
            if prob < 0.05:
                break
            c = self.conditions.get(int(idx), {})
            results.append({
                "condition":   c.get("name", "inconnu"),
                "label":       c.get("label", "Inconnu"),
                "probability": round(prob * 100, 1),
            })

        return {
            "detected_condition": condition.get("name", "inconnu"),
            "label":              condition.get("label", "Inconnu"),
            "confidence":         round(float(probs[top_idx]) * 100, 1),
            "urgency":            condition.get("urgency", "green"),
            "advice":             condition.get("advice", "Consultez un médecin."),
            "top3":               results,
        }
