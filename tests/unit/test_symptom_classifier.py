"""Tests unitaires — Classificateur de symptômes."""
import pytest
from django.test import TestCase


class TestDiseases(TestCase):

    def test_num_classes_is_20(self):
        from ai_models.symptom_classifier.diseases import DISEASES, NUM_CLASSES
        self.assertEqual(NUM_CLASSES, 20)
        self.assertEqual(len(DISEASES), 20)

    def test_all_diseases_have_required_fields(self):
        from ai_models.symptom_classifier.diseases import DISEASES
        required = ["id", "name", "label", "urgency", "symptoms", "first_aid", "specialist"]
        for d in DISEASES:
            for f in required:
                self.assertIn(f, d, f"Champ '{f}' manquant dans {d['name']}")

    def test_urgency_values_valid(self):
        from ai_models.symptom_classifier.diseases import DISEASES
        valid = {"green", "yellow", "red", "critical"}
        for d in DISEASES:
            self.assertIn(d["urgency"], valid,
                          f"Urgence invalide '{d['urgency']}' dans {d['name']}")

    def test_disease_ids_unique(self):
        from ai_models.symptom_classifier.diseases import DISEASES
        ids = [d["id"] for d in DISEASES]
        self.assertEqual(len(ids), len(set(ids)))

    def test_disease_names_unique(self):
        from ai_models.symptom_classifier.diseases import DISEASES
        names = [d["name"] for d in DISEASES]
        self.assertEqual(len(names), len(set(names)))

    def test_disease_by_id_lookup(self):
        from ai_models.symptom_classifier.diseases import DISEASES, DISEASE_BY_ID
        for d in DISEASES:
            self.assertEqual(DISEASE_BY_ID[d["id"]], d)

    def test_critical_diseases_present(self):
        from ai_models.symptom_classifier.diseases import DISEASES
        critical = [d["name"] for d in DISEASES if d["urgency"] == "critical"]
        self.assertIn("meningite",   critical)
        self.assertIn("appendicite", critical)

    def test_green_diseases_present(self):
        from ai_models.symptom_classifier.diseases import DISEASES
        green = [d["name"] for d in DISEASES if d["urgency"] == "green"]
        self.assertIn("grippe",        green)
        self.assertIn("conjonctivite", green)


class TestTextUtils(TestCase):

    def test_normalize_removes_accents(self):
        from ai_models.utils.text_utils import normalize_text
        result = normalize_text("Fièvre et céphalée")
        self.assertIn("fievre",   result)
        self.assertIn("cephalee", result)

    def test_normalize_lowercase(self):
        from ai_models.utils.text_utils import normalize_text
        self.assertEqual(normalize_text("FIEVRE"), "fievre")

    def test_normalize_removes_punctuation(self):
        from ai_models.utils.text_utils import normalize_text
        result = normalize_text("fièvre, toux!")
        self.assertNotIn(",", result)
        self.assertNotIn("!", result)

    def test_expand_synonyms_headache(self):
        from ai_models.utils.text_utils import normalize_text, expand_synonyms
        text     = normalize_text("j'ai une migraine")
        expanded = expand_synonyms(text)
        self.assertIn("maux de tete", expanded)

    def test_extract_duration_days(self):
        from ai_models.utils.text_utils import extract_duration
        self.assertEqual(extract_duration("depuis 3 jours"), 3)
        self.assertEqual(extract_duration("depuis 5 jours"), 5)

    def test_extract_duration_weeks(self):
        from ai_models.utils.text_utils import extract_duration
        self.assertEqual(extract_duration("depuis 2 semaines"), 14)
        self.assertEqual(extract_duration("depuis 1 semaine"),  7)

    def test_extract_duration_none(self):
        from ai_models.utils.text_utils import extract_duration
        self.assertIsNone(extract_duration("j'ai de la fièvre"))

    def test_extract_severity_severe(self):
        from ai_models.utils.text_utils import extract_severity
        self.assertEqual(extract_severity("douleur insupportable et intense"), "severe")

    def test_extract_severity_mild(self):
        from ai_models.utils.text_utils import extract_severity
        self.assertEqual(extract_severity("légère fièvre"), "mild")

    def test_extract_severity_moderate_default(self):
        from ai_models.utils.text_utils import extract_severity
        self.assertEqual(extract_severity("j'ai de la fièvre"), "moderate")

    def test_full_preprocess_pipeline(self):
        from ai_models.utils.text_utils import full_preprocess
        text   = "J'ai une MIGRAINE depuis 3 jours!"
        result = full_preprocess(text)
        # Doit être en minuscules, sans ponctuation
        self.assertEqual(result, result.lower())
        self.assertNotIn("!", result)

    def test_clean_ocr_text(self):
        from ai_models.utils.text_utils import clean_ocr_text
        dirty  = "C0artem  80mg\n\n\nparazetamol"
        result = clean_ocr_text(dirty)
        # Espaces doubles supprimés
        self.assertNotIn("  ", result)


class TestSymptomPreprocessor(TestCase):

    def _get_preprocessor(self):
        from ai_models.symptom_classifier.preprocessor import SymptomPreprocessor
        p = SymptomPreprocessor(tokenizer_path=None)
        p.fit(["j'ai de la fièvre", "maux de tête",
                "diarrhée aiguë", "toux sèche", "frissons"])
        return p

    def test_encode_returns_correct_shape(self):
        import numpy as np
        p      = self._get_preprocessor()
        result = p.encode("j'ai de la fièvre et des frissons")
        self.assertEqual(result.shape, (1, 256))

    def test_encode_returns_int32(self):
        import numpy as np
        p      = self._get_preprocessor()
        result = p.encode("fièvre")
        self.assertEqual(result.dtype, np.int32)

    def test_encode_batch_shape(self):
        p      = self._get_preprocessor()
        texts  = ["fièvre", "toux", "diarrhée"]
        result = p.encode_batch(texts)
        self.assertEqual(result.shape, (3, 256))

    def test_extract_metadata_duration(self):
        p    = self._get_preprocessor()
        meta = p.extract_metadata("j'ai une forte fièvre depuis 3 jours")
        self.assertEqual(meta["duration_days"], 3)

    def test_extract_metadata_severity(self):
        p    = self._get_preprocessor()
        meta = p.extract_metadata("douleur insupportable")
        self.assertEqual(meta["severity"], "severe")

    def test_save_and_load_tokenizer(self):
        import tempfile, os, json
        from pathlib import Path
        p = self._get_preprocessor()
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "tokenizer.json"
            p.save_tokenizer(path)
            self.assertTrue(path.exists())
            with open(path) as f:
                data = json.load(f)
            self.assertIn("word_index", data)


class TestSymptomPredictor(TestCase):

    def test_get_urgency_critical(self):
        from ai_models.symptom_classifier.predictor import SymptomPredictor
        p     = SymptomPredictor.__new__(SymptomPredictor)
        preds = [{"urgency": "critical", "disease": "meningite"}]
        self.assertEqual(p.get_urgency(preds), "critical")

    def test_get_urgency_red_over_green(self):
        from ai_models.symptom_classifier.predictor import SymptomPredictor
        p     = SymptomPredictor.__new__(SymptomPredictor)
        preds = [
            {"urgency": "green", "disease": "grippe"},
            {"urgency": "red",   "disease": "cholera"},
        ]
        self.assertEqual(p.get_urgency(preds), "red")

    def test_get_urgency_empty_returns_green(self):
        from ai_models.symptom_classifier.predictor import SymptomPredictor
        p = SymptomPredictor.__new__(SymptomPredictor)
        self.assertEqual(p.get_urgency([]), "green")

    def test_predict_with_mock_model(self):
        import numpy as np
        from unittest.mock import MagicMock, patch
        from ai_models.symptom_classifier.preprocessor import SymptomPreprocessor

        with patch("ai_models.symptom_classifier.predictor.ModelLoader") as mock_loader:
            mock_model = MagicMock()
            probs      = np.zeros(20)
            probs[0]   = 0.87  # paludisme_simple
            probs[4]   = 0.08  # grippe
            mock_model.predict.return_value = np.array([probs])
            mock_loader.load.return_value   = mock_model

            from ai_models.symptom_classifier.predictor import SymptomPredictor
            predictor              = SymptomPredictor.__new__(SymptomPredictor)
            predictor.model        = mock_model
            predictor.preprocessor = SymptomPreprocessor(tokenizer_path=None)
            predictor.preprocessor.fit(["fièvre"])

            result = predictor.predict("j'ai de la fièvre et des frissons")

            self.assertIsInstance(result, list)
            self.assertGreater(len(result), 0)
            self.assertEqual(result[0]["rank"], 1)
            self.assertEqual(result[0]["disease"], "paludisme_simple")
            self.assertAlmostEqual(result[0]["probability"], 0.87, places=2)
