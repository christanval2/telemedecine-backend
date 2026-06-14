"""Tests unitaires — Détecteur de paludisme."""
import numpy as np
from io import BytesIO
from PIL import Image
from django.test import TestCase
from unittest.mock import MagicMock, patch


def make_fake_image(size=(224, 224), color=None):
    """Crée une image PIL factice pour les tests."""
    if color:
        arr = np.full((*size, 3), color, dtype=np.uint8)
    else:
        arr = np.random.randint(0, 255, (*size, 3), dtype=np.uint8)
    img    = Image.fromarray(arr)
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


class TestMalariaPreprocessor(TestCase):

    def setUp(self):
        from ai_models.malaria_detector.preprocessor import MalariaPreprocessor
        self.preprocessor = MalariaPreprocessor()

    def test_output_shape_is_correct(self):
        fake_img = make_fake_image()
        result   = self.preprocessor.process(fake_img)
        self.assertEqual(result.shape, (1, 224, 224, 3))

    def test_output_is_float32(self):
        result = self.preprocessor.process(make_fake_image())
        self.assertEqual(result.dtype, np.float32)

    def test_values_normalized_0_to_1(self):
        result = self.preprocessor.process(make_fake_image())
        self.assertGreaterEqual(float(result.min()), 0.0)
        self.assertLessEqual(float(result.max()), 1.0)

    def test_small_image_resized(self):
        """Une image 50x50 doit être redimensionnée à 224x224."""
        result = self.preprocessor.process(make_fake_image(size=(50, 50)))
        self.assertEqual(result.shape, (1, 224, 224, 3))

    def test_large_image_resized(self):
        """Une image 1000x1000 doit être redimensionnée à 224x224."""
        result = self.preprocessor.process(make_fake_image(size=(1000, 1000)))
        self.assertEqual(result.shape, (1, 224, 224, 3))

    def test_augmentation_returns_multiple_variants(self):
        img  = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        aug  = self.preprocessor.augment_for_training(img.astype(np.float32) / 255.0)
        self.assertGreater(len(aug), 1)

    def test_enhance_microscope_does_not_crash(self):
        from ai_models.utils.image_utils import enhance_microscope_image
        img    = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        result = enhance_microscope_image(img)
        self.assertEqual(result.shape, img.shape)


class TestMalariaPredictor(TestCase):

    def _mock_predictor(self, probs):
        """Crée un prédicteur avec un modèle mocké."""
        with patch("ai_models.malaria_detector.predictor.ModelLoader") as mock_loader:
            mock_model = MagicMock()
            mock_model.predict.return_value = np.array([probs])
            mock_loader.load.return_value   = mock_model

            from ai_models.malaria_detector.predictor import MalariaPredictor
            predictor              = MalariaPredictor.__new__(MalariaPredictor)
            predictor.model        = mock_model
            from ai_models.malaria_detector.preprocessor import MalariaPreprocessor
            predictor.preprocessor = MalariaPreprocessor()
            return predictor

    def test_negative_result(self):
        predictor = self._mock_predictor([0.92, 0.08])
        result    = predictor.predict(make_fake_image())
        self.assertFalse(result["is_positive"])
        self.assertIsNone(result["plasmodium_type"])
        self.assertIsNone(result["parasitemia_rate"])

    def test_positive_result(self):
        predictor = self._mock_predictor([0.05, 0.95])
        result    = predictor.predict(make_fake_image())
        self.assertTrue(result["is_positive"])
        self.assertIsNotNone(result["plasmodium_type"])
        self.assertIsNotNone(result["parasitemia_rate"])

    def test_borderline_case_negative(self):
        """Probabilité exactement en dessous du seuil → négatif."""
        predictor = self._mock_predictor([0.36, 0.64])
        result    = predictor.predict(make_fake_image())
        self.assertFalse(result["is_positive"])

    def test_borderline_case_positive(self):
        """Probabilité exactement au seuil → positif."""
        predictor = self._mock_predictor([0.35, 0.65])
        result    = predictor.predict(make_fake_image())
        self.assertTrue(result["is_positive"])

    def test_result_has_all_required_keys(self):
        predictor = self._mock_predictor([0.1, 0.9])
        result    = predictor.predict(make_fake_image())
        required  = ["is_positive", "confidence", "prob_positive",
                     "prob_negative", "plasmodium_type",
                     "parasitemia_rate", "recommendation"]
        for key in required:
            self.assertIn(key, result, f"Clé manquante : {key}")

    def test_confidence_between_0_and_1(self):
        predictor = self._mock_predictor([0.2, 0.8])
        result    = predictor.predict(make_fake_image())
        self.assertGreaterEqual(result["confidence"], 0.0)
        self.assertLessEqual(result["confidence"],    1.0)

    def test_prob_percentages_sum_100(self):
        predictor = self._mock_predictor([0.3, 0.7])
        result    = predictor.predict(make_fake_image())
        total     = result["prob_positive"] + result["prob_negative"]
        self.assertAlmostEqual(total, 100.0, delta=0.5)

    def test_parasitemia_levels(self):
        predictor = self._mock_predictor([0.0, 1.0])
        predictor2 = self._mock_predictor([0.2, 0.8])
        r1 = predictor._estimate_parasitemia(0.95)
        r2 = predictor2._estimate_parasitemia(0.75)
        r3 = predictor._estimate_parasitemia(0.66)
        self.assertIn("élevée",  r1)
        self.assertIn("modérée", r2)
        self.assertIn("faible",  r3)

    def test_recommendation_positive_urgent(self):
        predictor = self._mock_predictor([0.05, 0.95])
        rec       = predictor._get_recommendation(True, 0.95)
        self.assertIn("URGENT", rec)

    def test_recommendation_negative(self):
        predictor = self._mock_predictor([0.9, 0.1])
        rec       = predictor._get_recommendation(False, 0.1)
        self.assertIn("négatif", rec.lower())

    def test_plasmodium_type_high_confidence(self):
        predictor = self._mock_predictor([0.05, 0.95])
        ptype     = predictor._detect_plasmodium_type(0.95)
        self.assertIn("falciparum", ptype.lower())

    def test_plasmodium_type_low_confidence(self):
        predictor = self._mock_predictor([0.35, 0.65])
        ptype     = predictor._detect_plasmodium_type(0.67)
        self.assertIn("indéterminé", ptype.lower())
