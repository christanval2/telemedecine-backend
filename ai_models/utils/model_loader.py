"""
CamerDoc — Chargeur de modèles TensorFlow
Charge les modèles une seule fois en mémoire (singleton).
"""
import os
import logging
import tensorflow as tf
from pathlib import Path

logger = logging.getLogger(__name__)

_model_cache: dict = {}


class ModelLoader:
    """
    Charge et met en cache les modèles TensorFlow.
    Évite de recharger le même modèle à chaque requête.
    """

    @staticmethod
    def load(model_path: str | Path) -> tf.keras.Model:
        path = str(model_path)

        if path in _model_cache:
            logger.debug(f"Modèle chargé depuis le cache : {path}")
            return _model_cache[path]

        if not Path(path).exists():
            logger.warning(f"Modèle introuvable : {path}. Modèle factice utilisé.")
            return ModelLoader._dummy_model()

        logger.info(f"Chargement du modèle : {path}")
        try:
            model = tf.keras.models.load_model(path)
            _model_cache[path] = model
            logger.info(f"Modèle chargé avec succès : {path}")
            return model
        except Exception as e:
            logger.error(f"Erreur chargement modèle {path} : {e}")
            return ModelLoader._dummy_model()

    @staticmethod
    def clear_cache():
        """Vide le cache (utile pour les tests)."""
        _model_cache.clear()

    @staticmethod
    def _dummy_model():
        """
        Modèle factice retourné quand le modèle réel
        n'est pas encore entraîné (phase de développement).
        """
        return _DummyModel()


class _DummyModel:
    """Modèle factice pour le développement sans modèle entraîné."""

    def predict(self, x, *args, **kwargs):
        import numpy as np
        # Retourne des probabilités uniformes
        if hasattr(x, 'shape'):
            batch = x.shape[0] if len(x.shape) > 1 else 1
        else:
            batch = 1
        return np.ones((batch, 20)) / 20
