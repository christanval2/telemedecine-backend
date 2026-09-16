"""
CamerDoc - Service central IA
Orchestre tous les modèles TensorFlow
"""
import logging
from ai_models.utils.text_utils import normalize_text
from django.conf import settings
from core.utils.llm import (
    ask_llm,
    image_advice_prompt,
    image_advice_system,
    symptom_advice_prompt,
    symptom_advice_system,
)
from ai_models.symptom_classifier.predictor import SymptomPredictor
from ai_models.malaria_detector.predictor import MalariaPredictor
from ai_models.ocr_engine.extractor import OCRExtractor
from ai_models.skin_analyzer.predictor import SkinPredictor
from ai_models.lab_analyzer.parser import LabParser
from .models import AISymptomSession, AIDiagnosis, AIRecommendation, AIImageAnalysis, MedicalImage
from django.utils import timezone

logger = logging.getLogger(__name__)

URGENCY_LEVELS = {
    'green':    'Léger — Repos à domicile conseillé',
    'yellow':   'Modéré — Consultation médicale recommandée',
    'red':      'Urgent — Consultez un médecin rapidement',
    'critical': 'Critique — Rendez-vous aux urgences immédiatement',
}


class AIService:
    def __init__(self):
        self.symptom_predictor  = SymptomPredictor()
        self.malaria_predictor  = MalariaPredictor()
        self.ocr_extractor      = OCRExtractor()
        self.skin_predictor     = SkinPredictor()
        self.lab_parser         = LabParser()

    # ─── Symptômes ──────────────────────────────────────────────
    def analyze_symptoms(self, patient, symptoms_text, context=None):
        session = AISymptomSession.objects.create(
            patient=patient,
            symptoms_text=symptoms_text,
            context_data=context or {},
        )
        try:
            predictions = self.symptom_predictor.predict(symptoms_text)
            urgency     = self._compute_urgency(predictions)
            session.ai_raw_output = {'predictions': predictions, 'urgency': urgency}
            session.severity_level = urgency
            session.save()
            for rank, prediction in enumerate(predictions[:settings.AI_MAX_DIAGNOSES], start=1):
                AIDiagnosis.objects.update_or_create(
                    session=session,
                    rank=rank,
                    defaults={
                        "disease_name": prediction.get("disease") or prediction.get("label") or "Inconnu",
                        "probability":  prediction.get("probability") or 0,
                    },
                )
            AIRecommendation.objects.update_or_create(
                session=session,
                defaults={
                    "urgency_level":  urgency,
                    "recommendation": "Urgences" if urgency in ("red", "critical") else "Consultation recommandée" if urgency == "yellow" else "Surveillance",
                    "advice_text":    self._get_advice(predictions, urgency, symptoms_text, context or {}),
                    "first_aid_tips": predictions[0].get("first_aid", "") if predictions else "",
                },
            )
            return {
                'session_id':    session.id,
                'diagnoses':     predictions[:settings.AI_MAX_DIAGNOSES],
                'urgency_level': urgency,
                'urgency_label': URGENCY_LEVELS[urgency],
                'advice':        self._get_advice(predictions, urgency, symptoms_text, context or {}),
                'created_at':    session.created_at,
            }
        except Exception as e:
            logger.error(f'Erreur analyse symptômes: {e}')
            raise

    # ─── Paludisme ──────────────────────────────────────────────
    def detect_malaria(self, patient, image_file):
        medical_image = MedicalImage.objects.create(
            patient=patient,
            uploaded_by=patient.user,
            image_type='malaria_slide',
            image=image_file,
        )
        try:
            result = self.malaria_predictor.predict(image_file)
            AIImageAnalysis.objects.create(
                image=medical_image,
                analysis_type='malaria_detection',
                result_label='Positif' if result['is_positive'] else 'Négatif',
                confidence_score=result['confidence'],
                result_details=result,
            )
            return {
                'is_positive':      result['is_positive'],
                'confidence':       result['confidence'],
                'parasitemia_rate': result.get('parasitemia_rate'),
                'plasmodium_type':  result.get('plasmodium_type'),
                'recommendation':   self._malaria_recommendation(result),
                'llm_advice':       self._llm_image_advice('malaria_detection', result),
                'image_id':         medical_image.id,
            }
        except Exception as e:
            logger.error(f'Erreur détection paludisme: {e}')
            raise

    # ─── OCR Ordonnance ─────────────────────────────────────────
    def ocr_prescription(self, patient, image_file):
        medical_image = MedicalImage.objects.create(
            patient=patient,
            uploaded_by=patient.user,
            image_type='prescription',
            image=image_file,
        )
        result = self.ocr_extractor.extract(image_file)
        result['llm_advice'] = self._llm_image_advice('prescription_ocr', result)
        return {'image_id': medical_image.id, **result}

    # ─── Peau ───────────────────────────────────────────────────
    def analyze_skin(self, patient, image_file):
        medical_image = MedicalImage.objects.create(
            patient=patient,
            uploaded_by=patient.user,
            image_type='skin',
            image=image_file,
        )
        result = self.skin_predictor.predict(image_file)
        result['llm_advice'] = self._llm_image_advice('skin_analysis', result)
        return {'image_id': medical_image.id, **result}

    # ─── Résultats labo ─────────────────────────────────────────
    def analyze_lab_result(self, patient, image_file):
        medical_image = MedicalImage.objects.create(
            patient=patient,
            uploaded_by=patient.user,
            image_type='lab_result',
            image=image_file,
        )
        result = self.lab_parser.parse(image_file)
        result['llm_advice'] = self._llm_image_advice('lab_result', result)
        return {'image_id': medical_image.id, **result}

    # ─── Helpers privés ─────────────────────────────────────────
    def _llm_image_advice(self, analysis_type: str, result: dict) -> str:
        return ask_llm(image_advice_prompt(analysis_type, result), image_advice_system())

    def _compute_urgency(self, predictions):
        CRITICAL = ['meningite', 'septicemie', 'accident vasculaire cerebral']
        RED      = ['paludisme grave', 'cholera', 'pneumonie severe', 'appendicite']
        YELLOW   = ['paludisme simple', 'typhoide', 'pneumonie legere', 'hepatite']
        top = normalize_text(predictions[0]['disease']) if predictions else ''
        if any(d in top for d in CRITICAL): return 'critical'
        if any(d in top for d in RED):      return 'red'
        if any(d in top for d in YELLOW):   return 'yellow'
        return 'green'

    def _get_advice(self, predictions, urgency, symptoms_text='', context=None):
        llm_text = ask_llm(
            symptom_advice_prompt(symptoms_text, predictions, urgency),
            symptom_advice_system(),
        )
        if llm_text:
            return llm_text
        advices = {
            'green':    'Reposez-vous, hydratez-vous bien. Consultez si les symptômes persistent plus de 48h.',
            'yellow':   'Prenez rendez-vous avec un médecin dans les 24h. Évitez l\'automédication.',
            'red':      'Consultez un médecin le plus tôt possible. N\'attendez pas.',
            'critical': 'Rendez-vous aux urgences immédiatement ou appelez le 15.',
        }
        return advices[urgency]

    def _malaria_recommendation(self, result):
        if result['is_positive']:
            return 'Test positif. Consultez un médecin immédiatement pour un traitement antipaludéen.'
        return 'Test négatif. Si les symptômes persistent, consultez un médecin.'
