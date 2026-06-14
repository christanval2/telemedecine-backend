"""Tests — Analyseur dermatologique."""
import pytest
import numpy as np
from io import BytesIO
from PIL import Image


def make_fake_image(size=(224, 224)):
    img    = Image.fromarray(np.random.randint(0, 255, (*size, 3), dtype=np.uint8))
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


class TestSkinConditions:

    def test_all_conditions_have_required_fields(self):
        from ai_models.skin_analyzer.model import SKIN_CONDITIONS
        required = ["id", "name", "label", "urgency", "advice"]
        for cond in SKIN_CONDITIONS:
            for field in required:
                assert field in cond, f"Champ '{field}' manquant dans {cond['name']}"

    def test_urgency_values_valid(self):
        from ai_models.skin_analyzer.model import SKIN_CONDITIONS
        valid = {"green", "yellow", "red", "critical"}
        for cond in SKIN_CONDITIONS:
            assert cond["urgency"] in valid, \
                f"Urgence invalide '{cond['urgency']}' dans {cond['name']}"

    def test_condition_ids_unique(self):
        from ai_models.skin_analyzer.model import SKIN_CONDITIONS
        ids = [c["id"] for c in SKIN_CONDITIONS]
        assert len(ids) == len(set(ids)), "IDs de conditions en double"

    def test_num_classes_matches_conditions(self):
        from ai_models.skin_analyzer.model import SKIN_CONDITIONS, NUM_CLASSES
        assert NUM_CLASSES == len(SKIN_CONDITIONS)


class TestSkinPreprocessor:

    def test_output_shape_correct(self):
        from ai_models.skin_analyzer.preprocessor import SkinPreprocessor
        preprocessor = SkinPreprocessor()
        fake_img     = make_fake_image()
        result       = preprocessor.process(fake_img)
        assert result.shape == (1, 224, 224, 3), \
            f"Shape attendu (1,224,224,3), obtenu {result.shape}"

    def test_output_normalized_0_1(self):
        from ai_models.skin_analyzer.preprocessor import SkinPreprocessor
        preprocessor = SkinPreprocessor()
        result       = preprocessor.process(make_fake_image())
        assert result.min() >= 0.0, "Valeur min < 0"
        assert result.max() <= 1.0, "Valeur max > 1"

    def test_clahe_does_not_crash(self):
        """L'amélioration CLAHE ne doit pas lever d'exception."""
        from ai_models.skin_analyzer.preprocessor import SkinPreprocessor
        import cv2
        preprocessor = SkinPreprocessor()
        arr  = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
        try:
            result = preprocessor._correct_illumination(arr)
            assert result.shape == arr.shape
        except Exception as e:
            pytest.fail(f"_correct_illumination a levé une exception : {e}")


class TestSkinPredictor:

    def test_predict_returns_required_keys(self):
        from unittest.mock import MagicMock, patch
        import numpy as np

        with patch("ai_models.skin_analyzer.predictor.ModelLoader") as mock_loader:
            mock_model = MagicMock()
            # Simuler probabilités : classe 7 (peau normale) la plus haute
            probs = np.zeros(8)
            probs[7] = 0.90
            probs[0] = 0.05
            probs[1] = 0.05
            mock_model.predict.return_value = np.array([probs])
            mock_loader.load.return_value   = mock_model

            from ai_models.skin_analyzer.predictor import SkinPredictor
            predictor = SkinPredictor.__new__(SkinPredictor)
            predictor.model = mock_model
            from ai_models.skin_analyzer.model import SKIN_CONDITIONS
            predictor.conditions = {c["id"]: c for c in SKIN_CONDITIONS}
            from ai_models.skin_analyzer.preprocessor import SkinPreprocessor
            predictor.preprocessor = SkinPreprocessor()

            result = predictor.predict(make_fake_image())

            assert "detected_condition" in result
            assert "label"              in result
            assert "confidence"         in result
            assert "urgency"            in result
            assert "advice"             in result
            assert "top3"               in result
            assert isinstance(result["top3"], list)
