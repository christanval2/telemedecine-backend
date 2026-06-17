"""
CamerDoc — Prétraitement des textes de symptômes
Tokenisation, padding, gestion du vocabulaire
"""
import json
import logging
import numpy as np
from pathlib import Path
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from ai_models.utils.text_utils import full_preprocess, extract_duration, extract_severity

logger = logging.getLogger(__name__)

MAX_LENGTH  = 256
VOCAB_SIZE  = 12000
TOKENIZER_PATH = Path(__file__).parent / "data" / "tokenizer.json"


class SymptomPreprocessor:
    def __init__(self, tokenizer_path: Path = TOKENIZER_PATH):
        self.max_length = MAX_LENGTH
        self.tokenizer  = Tokenizer(
            num_words=VOCAB_SIZE,
            oov_token="<OOV>",
            filters='!"#$%&()*+,-./:;<=>?@[\\]^_`{|}~\t\n',
        )
        if tokenizer_path and Path(tokenizer_path).exists():
            self._load_tokenizer(tokenizer_path)
            logger.info(f"Tokenizer chargé : {tokenizer_path}")
        else:
            logger.warning("Tokenizer non trouvé. Vocabulaire de secours utilisé.")
            self._fit_fallback_tokenizer()

    def _fit_fallback_tokenizer(self):
        from .diseases import DISEASES
        texts = []
        for disease in DISEASES:
            texts.extend([
                disease.get("label", ""),
                disease.get("name", ""),
                *disease.get("symptoms", []),
                disease.get("first_aid", ""),
            ])
        self.fit(texts)

    def _load_tokenizer(self, path: Path):
        with open(path, "r", encoding="utf-8") as f:
            config = json.load(f)
        self.tokenizer = Tokenizer()
        self.tokenizer.word_index = config["word_index"]

    def save_tokenizer(self, path: Path = TOKENIZER_PATH):
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"word_index": self.tokenizer.word_index}, f, ensure_ascii=False)
        logger.info(f"Tokenizer sauvegardé : {path}")

    def fit(self, texts: list[str]):
        """Entraîne le tokenizer sur un corpus."""
        cleaned = [full_preprocess(t) for t in texts]
        self.tokenizer.fit_on_texts(cleaned)
        logger.info(f"Tokenizer fitté. Vocabulaire : {len(self.tokenizer.word_index)} mots")

    def encode(self, text: str) -> np.ndarray:
        """
        Encode un texte en séquence paddée.
        Retourne un tableau numpy (1, MAX_LENGTH).
        """
        cleaned  = full_preprocess(text)
        sequence = self.tokenizer.texts_to_sequences([cleaned])
        padded   = pad_sequences(sequence, maxlen=self.max_length, padding="post",
                                 truncating="post")
        return padded.astype(np.int32)

    def encode_batch(self, texts: list[str]) -> np.ndarray:
        """Encode un lot de textes."""
        cleaned   = [full_preprocess(t) for t in texts]
        sequences = self.tokenizer.texts_to_sequences(cleaned)
        padded    = pad_sequences(sequences, maxlen=self.max_length, padding="post",
                                  truncating="post")
        return padded.astype(np.int32)

    def extract_metadata(self, text: str) -> dict:
        """
        Extrait les métadonnées du texte :
        durée des symptômes, sévérité perçue.
        """
        return {
            "duration_days": extract_duration(text),
            "severity":      extract_severity(text),
        }
