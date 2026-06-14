"""
CamerDoc — Extraction de texte depuis les images d'ordonnances
Utilise Tesseract OCR + NLP pour structurer le résultat
"""
import pytesseract
import logging
import re
from PIL import Image
import numpy as np
from ai_models.utils.text_utils import clean_ocr_text, normalize_text
from .preprocessor import OCRPreprocessor
from .parser import PrescriptionParser

logger = logging.getLogger(__name__)

# Configuration Tesseract optimisée pour le français/anglais manuscrit
TESSERACT_CONFIG = (
    "--oem 3 "          # LSTM engine
    "--psm 6 "          # Bloc de texte uniforme
    "-l fra+eng "       # Langues : français + anglais
)


class OCRExtractor:

    def __init__(self):
        self.preprocessor = OCRPreprocessor()
        self.parser       = PrescriptionParser()

    def extract(self, image_file) -> dict:
        """
        Pipeline complet :
        image → prétraitement → OCR → nettoyage → parsing structuré

        Retourne :
        {
          "raw_text":        str,       # texte brut OCR
          "confidence":      float,     # score de confiance
          "doctor_name":     str,
          "patient_name":    str,
          "date":            str,
          "medications":     [{"name", "dosage", "frequency", "duration"}],
          "warnings":        [str],     # alertes si médicament non reconnu
        }
        """
        try:
            binary = self.preprocessor.process(image_file)
            pil_img = Image.fromarray(binary)

            # OCR avec score de confiance
            data = pytesseract.image_to_data(
                pil_img, config=TESSERACT_CONFIG,
                output_type=pytesseract.Output.DICT
            )
            raw_text   = self._build_text(data)
            confidence = self._compute_confidence(data)
            cleaned    = clean_ocr_text(raw_text)

            parsed = self.parser.parse(cleaned)
            return {
                "raw_text":     raw_text,
                "cleaned_text": cleaned,
                "confidence":   round(confidence, 3),
                **parsed,
            }

        except Exception as e:
            logger.error(f"Erreur OCR : {e}")
            return {
                "raw_text":     "",
                "confidence":   0.0,
                "doctor_name":  None,
                "patient_name": None,
                "date":         None,
                "medications":  [],
                "warnings":     [f"Erreur de traitement : {str(e)}"],
            }

    def _build_text(self, data: dict) -> str:
        """Reconstruit le texte depuis les données Tesseract."""
        lines, current_line = [], []
        prev_line_num = -1
        for i, word in enumerate(data["text"]):
            if not word.strip():
                continue
            line_num = data["line_num"][i]
            if line_num != prev_line_num and current_line:
                lines.append(" ".join(current_line))
                current_line = []
            current_line.append(word)
            prev_line_num = line_num
        if current_line:
            lines.append(" ".join(current_line))
        return "\n".join(lines)

    def _compute_confidence(self, data: dict) -> float:
        """Calcule la confiance moyenne de l'OCR."""
        confs = [int(c) for c in data["conf"] if str(c).isdigit() and int(c) >= 0]
        return sum(confs) / len(confs) / 100 if confs else 0.0
