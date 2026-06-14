"""
CamerDoc — Prédicteur de maladies à partir des symptômes
"""
import numpy as np
import logging
from django.conf import settings
from ai_models.utils.model_loader import ModelLoader
from .preprocessor import SymptomPreprocessor
from .diseases import DISEASES, DISEASE_BY_ID

logger = logging.getLogger(__name__)

CONFIDENCE_THRESHOLD = 0.05   # Seuil minimum pour inclure un résultat
TOP_K                = 5      # Nombre maximum de diagnostics retournés


class SymptomPredictor:
    """
    Prédit les maladies probables à partir d'un texte de symptômes.
    """

    def __init__(self):
        self.preprocessor = SymptomPreprocessor()
        self.model        = ModelLoader.load(settings.SYMPTOM_CLASSIFIER_PATH)
        logger.info("SymptomPredictor initialisé")

    def predict(self, symptoms_text: str, top_k: int = TOP_K) -> list[dict]:
        """
        Retourne les top_k maladies les plus probables.

        Exemple de retour :
        [
          {
            "rank": 1,
            "disease": "paludisme_simple",
            "label": "Paludisme simple",
            "probability": 0.8734,
            "percentage": 87.3,
            "urgency": "yellow",
            "first_aid": "Consultez un médecin...",
            "specialist": "Médecin généraliste"
          },
          ...
        ]
        """
        encoded       = self.preprocessor.encode(symptoms_text)
        probabilities = self.model.predict(encoded, verbose=0)[0]
        metadata      = self.preprocessor.extract_metadata(symptoms_text)

        # Trier par probabilité décroissante
        top_indices = np.argsort(probabilities)[::-1][:top_k]

        results = []
        for rank, idx in enumerate(top_indices, start=1):
            prob = float(probabilities[idx])
            if prob < CONFIDENCE_THRESHOLD:
                break
            disease_info = DISEASE_BY_ID.get(int(idx), {})
            results.append({
                "rank":        rank,
                "disease":     disease_info.get("name", f"disease_{idx}"),
                "label":       disease_info.get("label", "Inconnu"),
                "icd10":       disease_info.get("icd10", ""),
                "probability": round(prob, 4),
                "percentage":  round(prob * 100, 1),
                "urgency":     disease_info.get("urgency", "yellow"),
                "first_aid":   disease_info.get("first_aid", ""),
                "specialist":  disease_info.get("specialist", "Médecin généraliste"),
                "metadata":    metadata,
            })
        return results

    def get_urgency(self, predictions: list[dict]) -> str:
        """
        Détermine le niveau d'urgence global à partir des prédictions.
        Retourne : 'green' | 'yellow' | 'red' | 'critical'
        """
        if not predictions:
            return "green"
        urgency_priority = {"critical": 4, "red": 3, "yellow": 2, "green": 1}
        top_urgency      = max(
            predictions[:3],
            key=lambda d: urgency_priority.get(d["urgency"], 0)
        )
        return top_urgency["urgency"]
