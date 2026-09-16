"""
CamerDoc — Prédicteur de maladies à partir des symptômes
"""
import json
import re
import numpy as np
import logging
from django.conf import settings
from core.utils.llm import ask_llm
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
        probabilities = self._apply_heuristic_probabilities(symptoms_text, probabilities)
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
        results = self._apply_llm_predictions(symptoms_text, results)
        return results

    def _apply_llm_predictions(self, symptoms_text: str, heuristic_results: list[dict]) -> list[dict]:
        try:
            prompt = self._llm_diagnosis_prompt(symptoms_text)
            raw = ask_llm(prompt, self._llm_diagnosis_system())
            parsed = self._parse_llm_diagnoses(raw)
            if not parsed:
                return heuristic_results
            total = sum(item['probability'] for item in parsed)
            if total <= 0:
                return heuristic_results
            for item in parsed:
                item['probability'] = round(item['probability'] / total, 4)
                item['percentage'] = round(item['probability'] * 100, 1)
            return parsed[:5]
        except Exception as e:
            logger.warning(f"Diagnostic LLM indisponible, fallback heuristique: {e}")
            return heuristic_results

    def _parse_llm_diagnoses(self, raw: str) -> list[dict]:
        text = raw.strip()
        if text.startswith('```'):
            text = re.sub(r'^```(?:json)?', '', text).strip()
            text = re.sub(r'```$', '', text).strip()
        data = json.loads(text)
        if isinstance(data, dict):
            data = data.get('diseases') or data.get('diagnoses') or data.get('results') or []
        if not isinstance(data, list):
            return []
        results = []
        for idx, item in enumerate(data[:5], start=1):
            disease_name = item.get('disease') or item.get('name')
            disease_info = DISEASE_BY_ID.get(next((d['id'] for d in DISEASES if d['name'] == disease_name), -1))
            if not disease_info:
                continue
            probability = float(item.get('probability') or item.get('score') or 0)
            if probability <= 0:
                continue
            results.append({
                "rank":        idx,
                "disease":     disease_info.get("name"),
                "label":       disease_info.get("label", "Inconnu"),
                "icd10":       disease_info.get("icd10", ""),
                "probability": probability,
                "percentage":  probability * 100,
                "urgency":     disease_info.get("urgency", "yellow"),
                "first_aid":   disease_info.get("first_aid", ""),
                "specialist":  disease_info.get("specialist", "Médecin généraliste"),
                "llm_reason":  item.get('reason') or item.get('explanation') or '',
            })
        return results

    def _llm_diagnosis_system(self) -> str:
        return (
            "Tu es un moteur de tri médical pour CamerDoc. "
            "Réponds uniquement en JSON valide, sans texte autour. "
            "Utilise uniquement les noms de maladies fournis. "
            "Retourne un tableau de 5 objets maximum avec: disease, probability, reason. "
            "Les probabilities doivent être entre 0 et 1 et refléter la probabilité relative."
        )

    def _llm_diagnosis_prompt(self, symptoms_text: str) -> str:
        diseases = [
            {
                "disease": d["name"],
                "label": d["label"],
                "symptoms": d.get("symptoms", []),
                "urgency": d.get("urgency"),
            }
            for d in DISEASES
        ]
        return json.dumps({
            "symptoms": symptoms_text,
            "diseases": diseases,
        }, ensure_ascii=False)

    def _apply_heuristic_probabilities(self, symptoms_text: str, model_probabilities: np.ndarray) -> np.ndarray:
        scores = np.zeros(len(DISEASES), dtype=float)
        text = self._normalize_symptoms(symptoms_text)
        for disease in DISEASES:
            matched = []
            for symptom in disease.get('symptoms', []):
                if self._contains_symptom(text, symptom):
                    matched.append(symptom)
            if matched:
                ratio = len(matched) / max(len(disease.get('symptoms', [])), 1)
                severity_bonus = 0.18 if disease.get('urgency') in ('red', 'critical') else 0.08 if disease.get('urgency') == 'yellow' else 0.0
                scores[disease['id']] = ratio + severity_bonus + (0.03 * min(len(matched), 3))
        if scores.max() <= 0:
            return model_probabilities
        scores += 0.01
        scores = scores / scores.sum()
        return scores

    def _normalize_symptoms(self, text: str) -> str:
        aliases = {
            'migraine': 'maux de tête',
            'mal de tête': 'maux de tête',
            'céphalées': 'maux de tête',
            'cephalees': 'maux de tête',
            'toux sèche': 'toux',
            'toux seche': 'toux',
            'respiration difficile': 'difficultés respiratoires',
            'essoufflement': 'difficultés respiratoires',
            'diarrhées': 'diarrhée',
            'diarrhee': 'diarrhée',
            'selles liquides': 'selles liquides fréquentes',
            'urine frequente': 'urines fréquentes',
            'urines fréquentes': 'urines fréquentes',
            'brulures': 'brûlures',
            'miction douloureuse': 'brûlures à la miction',
            'yeux rouge': 'yeux rouges',
            'mal de gorge': 'gorge douloureuse',
            'vomir': 'vomissements',
            'nausee': 'nausées',
            'nausea': 'nausées',
            'paleur': 'pâleur',
            'perte de gout': 'perte de goût',
            'perte d odorat': 'perte d\'odorat',
            'perte d\'odorat': 'perte d\'odorat',
            'perte de gout': 'perte de goût',
            'douleur ventre': 'douleur abdominale',
            'mal au ventre': 'douleur abdominale',
            'douleur poitrine': 'douleur thoracique',
            'confusion mentale': 'confusion',
            'évanouissement': 'perte de conscience',
            'evanouissement': 'perte de conscience',
            'crise': 'convulsions',
            'convulsion': 'convulsions',
            'nuque raide': 'raideur de la nuque',
            'lumiere': 'lumière',
            'lumière': 'lumière',
            'sensibilite': 'sensibilité',
            'sensibilité': 'sensibilité',
            'peau jaune': 'jaunisse',
            'jaune des yeux': 'jaunisse',
            'soif intense': 'soif excessive',
            'cicatrise lentement': 'cicatrisation lente',
            'cicatrisation lente': 'cicatrisation lente',
            'douleur bas ventre droit': 'douleur fosse iliaque droite',
            'douleur cote droit bas ventre': 'douleur fosse iliaque droite',
            'douleur pelvienne': 'douleur pelvienne',
            'demangeaisons yeux': 'démangeaisons oculaires',
            'gratte les yeux': 'démangeaisons oculaires',
        }
        normalized = text.lower()
        for alias, canonical in aliases.items():
            normalized = normalized.replace(alias, canonical)
        return normalized

    def _contains_symptom(self, text: str, symptom: str) -> bool:
        symptom = symptom.lower()
        words = [w for w in re.split(r'\W+', symptom) if len(w) > 2]
        if not words:
            return symptom in text
        if symptom in text:
            return True
        required = ['douleur', 'difficultés', 'difficulte']
        if any(w in symptom for w in required):
            return any(w in text for w in words)
        return sum(1 for w in words if w in text) >= min(2, len(words))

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
