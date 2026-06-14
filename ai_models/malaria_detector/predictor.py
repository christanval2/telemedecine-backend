"""
CamerDoc — Prédiction paludisme sur image de lame microscopique
"""
import numpy as np
import logging
from django.conf import settings
from ai_models.utils.model_loader import ModelLoader
from .preprocessor import MalariaPreprocessor

logger = logging.getLogger(__name__)

POSITIVE_THRESHOLD = 0.65


class MalariaPredictor:

    def __init__(self):
        self.model        = ModelLoader.load(settings.MALARIA_DETECTOR_PATH)
        self.preprocessor = MalariaPreprocessor()
        logger.info("MalariaPredictor initialisé")

    def predict(self, image_file) -> dict:
        """
        Retourne :
        {
          "is_positive":      bool,
          "confidence":       float,   # probabilité classe prédite
          "prob_positive":    float,   # P(positif)
          "prob_negative":    float,   # P(négatif)
          "plasmodium_type":  str | None,
          "parasitemia_rate": str | None,
          "recommendation":   str,
        }
        """
        img   = self.preprocessor.process(image_file)
        probs = self.model.predict(img, verbose=0)[0]

        prob_negative = float(probs[0])
        prob_positive = float(probs[1])
        is_positive   = prob_positive >= POSITIVE_THRESHOLD

        result = {
            "is_positive":      is_positive,
            "confidence":       round(prob_positive if is_positive else prob_negative, 4),
            "prob_positive":    round(prob_positive * 100, 1),
            "prob_negative":    round(prob_negative * 100, 1),
            "plasmodium_type":  self._detect_plasmodium_type(prob_positive) if is_positive else None,
            "parasitemia_rate": self._estimate_parasitemia(prob_positive) if is_positive else None,
            "recommendation":   self._get_recommendation(is_positive, prob_positive),
        }
        logger.info(f"Malaria prediction: positif={is_positive}, conf={result['confidence']}")
        return result

    def _detect_plasmodium_type(self, prob: float) -> str:
        """
        Estimation du type de plasmodium basée sur la probabilité.
        P. falciparum est le plus commun et dangereux au Cameroun.
        Un modèle dédié multi-classes serait plus précis.
        """
        if prob > 0.90:
            return "P. falciparum (probable)"
        if prob > 0.75:
            return "P. falciparum ou P. malariae"
        return "Type indéterminé — analyse microscopique recommandée"

    def _estimate_parasitemia(self, prob: float) -> str:
        """Estime le taux de parasitémie selon la probabilité."""
        if prob > 0.92: return "élevée (> 5%) — paludisme grave possible"
        if prob >= 0.75: return "modérée (1 - 5%)"
        return "faible (< 1%)"

    def _get_recommendation(self, is_positive: bool, prob: float) -> str:
        if not is_positive:
            return ("Résultat négatif. Si les symptômes persistent "
                    "(fièvre, frissons, maux de tête), consultez un médecin.")
        if prob > 0.90:
            return ("URGENT. Test très positif. Rendez-vous immédiatement "
                    "chez un médecin pour un traitement antipaludéen. "
                    "Ne tardez pas.")
        return ("Test positif. Consultez un médecin rapidement pour "
                "confirmer et démarrer le traitement antipaludéen.")
