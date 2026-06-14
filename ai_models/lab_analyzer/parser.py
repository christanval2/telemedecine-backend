"""
CamerDoc — Parseur de résultats de laboratoire
Extrait les valeurs numériques et les compare aux normes
"""
import re
import logging
import pytesseract
from PIL import Image
import numpy as np
from ai_models.utils.image_utils import load_image_from_file, remove_noise, deskew_image
from ai_models.utils.text_utils import clean_ocr_text
from .reference_values import LAB_REFERENCE_VALUES, get_status, get_interpretation

logger = logging.getLogger(__name__)

TESSERACT_CONFIG = "--oem 3 --psm 6 -l fra+eng"

# Patterns pour extraire les paramètres biologiques
PARAM_PATTERNS = [
    # Hémoglobine
    (r"h[eé]moglobin[e]?\s*[:\s]+(\d+[,\.]\d+|\d+)", "hemoglobine"),
    (r"hb\s*[:\s]+(\d+[,\.]\d+|\d+)", "hemoglobine"),
    # Globules blancs
    (r"globules?\s*blancs?\s*[:\s]+(\d+[,\.]\d+|\d+)", "globules_blancs"),
    (r"gb\s*[:\s]+(\d+[,\.]\d+|\d+)", "globules_blancs"),
    (r"wbc\s*[:\s]+(\d+[,\.]\d+|\d+)", "globules_blancs"),
    # Globules rouges
    (r"globules?\s*rouges?\s*[:\s]+(\d+[,\.]\d+|\d+)", "globules_rouges"),
    (r"gr\s*[:\s]+(\d+[,\.]\d+|\d+)", "globules_rouges"),
    (r"rbc\s*[:\s]+(\d+[,\.]\d+|\d+)", "globules_rouges"),
    # Plaquettes
    (r"plaquettes?\s*[:\s]+(\d+[,\.]\d+|\d+)", "plaquettes"),
    (r"plt\s*[:\s]+(\d+[,\.]\d+|\d+)", "plaquettes"),
    # Glycémie
    (r"glyc[eé]mie\s*[:\s]+(\d+[,\.]\d+|\d+)", "glycemie_jeun"),
    (r"glucose\s*[:\s]+(\d+[,\.]\d+|\d+)", "glycemie_jeun"),
    (r"hba1c\s*[:\s]+(\d+[,\.]\d+|\d+)", "hba1c"),
    # Fonction rénale
    (r"cr[eé]atinine\s*[:\s]+(\d+[,\.]\d+|\d+)", "creatinine"),
    (r"ur[eé]e\s*[:\s]+(\d+[,\.]\d+|\d+)", "uree"),
    # Fonction hépatique
    (r"alat\s*[:\s]+(\d+[,\.]\d+|\d+)", "alat"),
    (r"asat\s*[:\s]+(\d+[,\.]\d+|\d+)", "asat"),
    (r"tgp\s*[:\s]+(\d+[,\.]\d+|\d+)", "alat"),
    (r"tgo\s*[:\s]+(\d+[,\.]\d+|\d+)", "asat"),
    (r"bilirubine\s*[:\s]+(\d+[,\.]\d+|\d+)", "bilirubine_totale"),
    # Lipides
    (r"cholest[eé]rol\s*[:\s]+(\d+[,\.]\d+|\d+)", "cholesterol_total"),
    (r"ldl\s*[:\s]+(\d+[,\.]\d+|\d+)", "ldl"),
    (r"hdl\s*[:\s]+(\d+[,\.]\d+|\d+)", "hdl"),
    (r"trigl[yé]c[eé]rides?\s*[:\s]+(\d+[,\.]\d+|\d+)", "triglycerides"),
    # Thyroïde
    (r"tsh\s*[:\s]+(\d+[,\.]\d+|\d+)", "tsh"),
    # Inflammation
    (r"crp\s*[:\s]+(\d+[,\.]\d+|\d+)", "crp"),
    (r"vs\s*[:\s]+(\d+[,\.]\d+|\d+)", "vs"),
]


class LabParser:

    def parse(self, image_file) -> dict:
        """
        Extrait et interprète les valeurs biologiques d'une image.

        Retourne :
        {
          "raw_text":    str,
          "values": [
            {
              "parameter":      str,
              "label":          str,
              "value":          float,
              "unit":           str,
              "status":         "normal" | "high" | "low",
              "interpretation": str,
              "reference":      {"min": float, "max": float, "unit": str},
            },
            ...
          ],
          "summary":     str,
          "alerts":      [str],
        }
        """
        try:
            img = load_image_from_file(image_file)
            img = remove_noise(img)
            img = deskew_image(img)
            pil = Image.fromarray(img)

            raw_text = pytesseract.image_to_string(pil, config=TESSERACT_CONFIG)
            cleaned  = clean_ocr_text(raw_text)

            values   = self._extract_values(cleaned)
            alerts   = [v for v in values if v["status"] != "normal"]
            summary  = self._generate_summary(values, alerts)

            return {
                "raw_text": raw_text,
                "values":   values,
                "summary":  summary,
                "alerts":   [f"{a['label']} : {a['value']} {a['unit']} ({a['status'].upper()})"
                             for a in alerts],
            }
        except Exception as e:
            logger.error(f"Erreur analyse labo : {e}")
            return {"raw_text": "", "values": [], "summary": "Analyse impossible.", "alerts": []}

    def _extract_values(self, text: str, gender: str = "homme") -> list[dict]:
        """Extrait les valeurs numériques et les compare aux normes."""
        results   = []
        text_low  = text.lower()
        seen_params = set()

        for pattern, param_name in PARAM_PATTERNS:
            if param_name in seen_params:
                continue
            m = re.search(pattern, text_low, re.IGNORECASE)
            if not m:
                continue

            try:
                raw_val = m.group(1).replace(",", ".")
                value   = float(raw_val)
            except ValueError:
                continue

            status = get_status(param_name, value, gender)
            ref_key = f"{param_name}_{gender}" if f"{param_name}_{gender}" in LAB_REFERENCE_VALUES else param_name
            ref     = LAB_REFERENCE_VALUES.get(ref_key, {})

            results.append({
                "parameter":      param_name,
                "label":          ref.get("label", param_name.replace("_", " ").title()),
                "value":          value,
                "unit":           ref.get("unit", ""),
                "status":         status,
                "interpretation": get_interpretation(param_name, status) if status != "normal" else "Normal",
                "reference":      {
                    "min": ref.get("min"),
                    "max": ref.get("max"),
                    "unit": ref.get("unit", ""),
                },
            })
            seen_params.add(param_name)
        return results

    def _generate_summary(self, values: list, alerts: list) -> str:
        """Génère un résumé clinique clair pour le patient."""
        if not values:
            return "Aucune valeur n'a pu être extraite. Veuillez prendre une photo plus nette."
        total    = len(values)
        normal   = sum(1 for v in values if v["status"] == "normal")
        abnormal = total - normal
        if abnormal == 0:
            return f"Résultat normal. Tous les {total} paramètres sont dans les normes. ✅"
        alert_labels = [a["label"] for a in alerts[:3]]
        return (
            f"{normal}/{total} paramètres normaux. "
            f"{abnormal} valeur(s) anormale(s) : {', '.join(alert_labels)}. "
            f"Consultez un médecin pour interpréter ces résultats."
        )
