"""
Tests — Classificateur de symptômes
"""
import pytest
from unittest.mock import MagicMock, patch
import numpy as np
from ai_models.symptom_classifier.preprocessor import SymptomPreprocessor
from ai_models.symptom_classifier.diseases import DISEASES, DISEASE_BY_ID
from ai_models.utils.text_utils import (
    normalize_text, expand_synonyms, extract_duration, extract_severity
)


class TestTextUtils:

    def test_normalize_text(self):
        assert normalize_text("J'ai de la Fièvre!") == "j ai de la fievre"

    def test_normalize_removes_accents(self):
        result = normalize_text("fièvre et céphalée")
        assert "fievre" in result
        assert "cephalee" in result

    def test_expand_synonyms(self):
        text = normalize_text("j'ai une céphalée depuis hier")
        expanded = expand_synonyms(text)
        assert "maux de tete" in expanded or "cephalee" in expanded

    def test_extract_duration_days(self):
        assert extract_duration("depuis 3 jours") == 3

    def test_extract_duration_weeks(self):
        assert extract_duration("depuis 2 semaines") == 14

    def test_extract_duration_none(self):
        assert extract_duration("j'ai de la fièvre") is None

    def test_extract_severity_severe(self):
        assert extract_severity("douleur insupportable et intense") == "severe"

    def test_extract_severity_mild(self):
        assert extract_severity("légère fièvre") == "mild"

    def test_extract_severity_default(self):
        assert extract_severity("j'ai de la fièvre") == "moderate"


class TestSymptomPreprocessor:

    def setup_method(self):
        self.preprocessor = SymptomPreprocessor(tokenizer_path=None)

    def test_encode_returns_correct_shape(self):
        # Fit sur un mini corpus
        self.preprocessor.fit(["j'ai de la fièvre", "maux de tête"])
        result = self.preprocessor.encode("j'ai de la fièvre et des frissons")
        assert result.shape == (1, 256)

    def test_encode_batch(self):
        self.preprocessor.fit(["j'ai de la fièvre", "maux de tête"])
        texts  = ["fièvre", "toux", "diarrhée"]
        result = self.preprocessor.encode_batch(texts)
        assert result.shape == (3, 256)

    def test_extract_metadata(self):
        meta = self.preprocessor.extract_metadata(
            "j'ai une forte fièvre depuis 3 jours"
        )
        assert meta["duration_days"] == 3
        assert meta["severity"] in ("mild", "moderate", "severe")


class TestDiseases:

    def test_all_diseases_have_required_fields(self):
        required = ["id", "name", "label", "urgency", "symptoms", "first_aid"]
        for d in DISEASES:
            for field in required:
                assert field in d, f"Champ manquant '{field}' dans {d['name']}"

    def test_urgency_values_valid(self):
        valid = {"green", "yellow", "red", "critical"}
        for d in DISEASES:
            assert d["urgency"] in valid, f"Urgence invalide dans {d['name']}"

    def test_disease_ids_unique(self):
        ids = [d["id"] for d in DISEASES]
        assert len(ids) == len(set(ids))

    def test_disease_by_id_lookup(self):
        for d in DISEASES:
            assert DISEASE_BY_ID[d["id"]] == d


class TestSymptomPredictor:

    @patch("ai_models.symptom_classifier.predictor.ModelLoader")
    def test_predict_returns_list(self, mock_loader):
        mock_model = MagicMock()
        mock_model.predict.return_value = np.ones((1, 20)) / 20
        mock_loader.load.return_value   = mock_model

        from ai_models.symptom_classifier.predictor import SymptomPredictor
        predictor = SymptomPredictor.__new__(SymptomPredictor)
        predictor.model        = mock_model
        predictor.preprocessor = MagicMock()
        predictor.preprocessor.encode.return_value = np.zeros((1, 256))
        predictor.preprocessor.extract_metadata.return_value = {}

        result = predictor.predict("j'ai de la fièvre")
        assert isinstance(result, list)
        assert len(result) > 0

    def test_get_urgency_critical(self):
        from ai_models.symptom_classifier.predictor import SymptomPredictor
        predictor = SymptomPredictor.__new__(SymptomPredictor)
        preds = [{"urgency": "critical", "disease": "meningite"}]
        assert predictor.get_urgency(preds) == "critical"

    def test_get_urgency_empty(self):
        from ai_models.symptom_classifier.predictor import SymptomPredictor
        predictor = SymptomPredictor.__new__(SymptomPredictor)
        assert predictor.get_urgency([]) == "green"
