"""Tests — Module AI Engine."""
from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch, MagicMock
import numpy as np


def setup_patient():
    from apps.users.models import Role, User
    from apps.patients.models import PatientProfile
    r, _ = Role.objects.get_or_create(name="patient")
    u = User.objects.create_user(
        phone="+237699004001", password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PatientProfile.objects.get_or_create(user=u)
    return u, p


class TestSymptomCheckEndpoint(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user, _ = setup_patient()
        self.client.force_authenticate(user=self.user)

    @patch("apps.ai_engine.views.ai_service")
    def test_symptom_check_returns_result(self, mock_svc):
        mock_svc.analyze_symptoms.return_value = {
            "session_id":    1,
            "diagnoses":     [{"rank": 1, "disease": "paludisme_simple",
                               "label": "Paludisme simple", "probability": 0.87,
                               "percentage": 87.0, "urgency": "yellow",
                               "first_aid": "Consultez.", "specialist": "Médecin"}],
            "urgency_level": "yellow",
            "urgency_label": "Modéré — Consultation recommandée",
            "advice":        "Consultez un médecin.",
            "created_at":    "2025-01-01T00:00:00Z",
        }
        res = self.client.post("/api/v1/ai/symptom-check/", {
            "symptoms_text": "J'ai de la fièvre et des frissons depuis 2 jours",
        })
        self.assertEqual(res.status_code, 200)
        self.assertIn("diagnoses",     res.data)
        self.assertIn("urgency_level", res.data)

    def test_symptom_check_requires_text(self):
        res = self.client.post("/api/v1/ai/symptom-check/", {"symptoms_text": "ab"})
        self.assertEqual(res.status_code, 400)

    def test_unauthenticated_denied(self):
        self.client.force_authenticate(user=None)
        res = self.client.post("/api/v1/ai/symptom-check/",
                               {"symptoms_text": "fièvre"})
        self.assertEqual(res.status_code, 401)


class TestAIService(TestCase):
    @patch("apps.ai_engine.services.SymptomPredictor")
    def test_analyze_symptoms_saves_session(self, mock_predictor_cls):
        from apps.ai_engine.services import AIService
        from apps.patients.models    import PatientProfile
        from apps.users.models       import Role, User

        r, _ = Role.objects.get_or_create(name="patient")
        u = User.objects.create_user(
            phone="+237699004002", password="pass",
            role=r, is_active=True)
        p, _ = PatientProfile.objects.get_or_create(user=u)

        mock_predictor = MagicMock()
        mock_predictor.predict.return_value = [
            {"rank": 1, "disease": "grippe", "label": "Grippe",
             "probability": 0.75, "percentage": 75.0, "urgency": "green",
             "first_aid": "Repos.", "specialist": "Médecin", "icd10": "J10",
             "metadata": {}}
        ]
        mock_predictor_cls.return_value = mock_predictor

        svc = AIService()
        svc.symptom_predictor = mock_predictor
        result = svc.analyze_symptoms(patient=p, symptoms_text="j'ai la toux")

        self.assertIn("session_id",    result)
        self.assertIn("diagnoses",     result)
        self.assertIn("urgency_level", result)

        from apps.ai_engine.models import AISymptomSession
        self.assertTrue(AISymptomSession.objects.filter(patient=p).exists())
