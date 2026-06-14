"""Tests unitaires — Service IA Central."""
from django.test import TestCase
from unittest.mock import patch, MagicMock
import numpy as np


class TestAIServiceUrgencyComputation(TestCase):
    """Teste le calcul du niveau d'urgence par le service IA."""

    def _get_service(self):
        from apps.ai_engine.services import AIService
        svc = AIService.__new__(AIService)
        return svc

    def test_critical_disease_returns_critical(self):
        svc = self._get_service()
        preds = [{"disease": "meningite", "urgency": "critical", "probability": 0.9}]
        self.assertEqual(svc._compute_urgency(preds), "critical")

    def test_red_disease(self):
        svc = self._get_service()
        preds = [{"disease": "cholera", "urgency": "red", "probability": 0.8}]
        self.assertEqual(svc._compute_urgency(preds), "red")

    def test_yellow_disease(self):
        svc = self._get_service()
        preds = [{"disease": "typhoide", "urgency": "yellow", "probability": 0.7}]
        self.assertEqual(svc._compute_urgency(preds), "yellow")

    def test_green_default(self):
        svc = self._get_service()
        preds = [{"disease": "grippe", "urgency": "green", "probability": 0.6}]
        self.assertEqual(svc._compute_urgency(preds), "green")

    def test_empty_predictions(self):
        svc = self._get_service()
        self.assertEqual(svc._compute_urgency([]), "green")

    def test_malaria_recommendation_positive(self):
        svc = self._get_service()
        result = {"is_positive": True, "confidence": 0.92}
        rec = svc._malaria_recommendation(result)
        self.assertIn("positif", rec.lower())
        self.assertIn("médecin", rec.lower())

    def test_malaria_recommendation_negative(self):
        svc = self._get_service()
        result = {"is_positive": False, "confidence": 0.88}
        rec = svc._malaria_recommendation(result)
        self.assertIn("négatif", rec.lower())


class TestAIEngineModels(TestCase):
    """Teste les modèles Django du module ai_engine."""

    def setUp(self):
        from apps.users.models import Role, User
        from apps.patients.models import PatientProfile
        r, _ = Role.objects.get_or_create(name="patient")
        u = User.objects.create_user(
            phone="+237699099001", password="pass",
            role=r, is_active=True)
        self.patient, _ = PatientProfile.objects.get_or_create(user=u)

    def test_create_symptom_session(self):
        from apps.ai_engine.models import AISymptomSession
        session = AISymptomSession.objects.create(
            patient=self.patient,
            symptoms_text="Fièvre et frissons depuis 2 jours",
            severity_level="moderate",
        )
        self.assertEqual(session.patient, self.patient)
        self.assertIsNotNone(session.created_at)

    def test_create_medical_image(self):
        from apps.ai_engine.models import MedicalImage
        img = MedicalImage.objects.create(
            patient=self.patient,
            uploaded_by=self.patient.user,
            image_type="malaria_slide",
            image="test/path.jpg",
        )
        self.assertEqual(img.image_type, "malaria_slide")
