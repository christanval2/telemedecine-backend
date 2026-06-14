"""
Tests — Détecteur de paludisme
"""
import pytest
import numpy as np
from unittest.mock import MagicMock, patch, mock_open
from io import BytesIO
from PIL import Image


def make_fake_image_file(size=(224, 224)):
    """Crée un fichier image factice pour les tests."""
    img    = Image.fromarray(np.random.randint(0, 255, (*size, 3), dtype=np.uint8))
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


class TestMalariaPreprocessor:

    def test_process_output_shape(self):
        from ai_models.malaria_detector.preprocessor import MalariaPreprocessor
        preprocessor = MalariaPreprocessor()
        fake_img = make_fake_image_file()
        result = preprocessor.process(fake_img)
        assert result.shape == (1, 224, 224, 3)

    def test_output_normalized(self):
        from ai_models.malaria_detector.preprocessor import MalariaPreprocessor
        preprocessor = MalariaPreprocessor()
        fake_img = make_fake_image_file()
        result = preprocessor.process(fake_img)
        assert result.min() >= 0.0
        assert result.max() <= 1.0


class TestMalariaPredictor:

    @patch("ai_models.malaria_detector.predictor.ModelLoader")
    def test_predict_negative(self, mock_loader):
        mock_model = MagicMock()
        mock_model.predict.return_value = np.array([[0.9, 0.1]])   # Négatif
        mock_loader.load.return_value   = mock_model

        from ai_models.malaria_detector.predictor import MalariaPredictor
        predictor = MalariaPredictor.__new__(MalariaPredictor)
        predictor.model = mock_model
        from ai_models.malaria_detector.preprocessor import MalariaPreprocessor
        predictor.preprocessor = MalariaPreprocessor()

        result = predictor.predict(make_fake_image_file())
        assert result["is_positive"] is False
        assert "recommendation" in result

    @patch("ai_models.malaria_detector.predictor.ModelLoader")
    def test_predict_positive(self, mock_loader):
        mock_model = MagicMock()
        mock_model.predict.return_value = np.array([[0.05, 0.95]])   # Positif
        mock_loader.load.return_value   = mock_model

        from ai_models.malaria_detector.predictor import MalariaPredictor
        predictor = MalariaPredictor.__new__(MalariaPredictor)
        predictor.model = mock_model
        from ai_models.malaria_detector.preprocessor import MalariaPreprocessor
        predictor.preprocessor = MalariaPreprocessor()

        result = predictor.predict(make_fake_image_file())
        assert result["is_positive"] is True
        assert result["plasmodium_type"] is not None
        assert result["parasitemia_rate"] is not None
