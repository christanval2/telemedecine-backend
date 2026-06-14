"""
CamerDoc — Parseur de texte OCR pour ordonnances médicales
Extrait de façon structurée : médecin, patient, médicaments, dosages
"""
import re
import logging
from datetime import datetime

from ai_models.utils.text_utils import clean_ocr_text, normalize_text 

logger = logging.getLogger(__name__)

# ─── Médicaments courants au Cameroun ─────────────────────────────────────────
KNOWN_MEDICATIONS = {
    # Antipaludéens
    "coartem": "Coartem (Artéméther/Luméfantrine)",
    "artesunat": "Artésunate",
    "quinine": "Quinine",
    "artesiane": "Artésiane",
    # Antibiotiques
    "amoxicillin": "Amoxicilline",
    "amoxiciline": "Amoxicilline",
    "ampicillin": "Ampicilline",
    "ciprofloxacin": "Ciprofloxacine",
    "metronidazol": "Métronidazole",
    "flagyl": "Flagyl (Métronidazole)",
    "cotrimoxazol": "Cotrimoxazole",
    # Analgésiques / Antipyrétiques
    "paracetamol": "Paracétamol",
    "panadol": "Panadol (Paracétamol)",
    "ibuprofen": "Ibuprofène",
    "ibuprofene": "Ibuprofène",
    "aspirine": "Aspirine",
    # Vitamines
    "vitamine c": "Vitamine C",
    "vitamine b12": "Vitamine B12",
    "folic acid": "Acide folique",
    # Antidiarrhéiques
    "orasel": "Orasel (SRO)",
    "loperamide": "Lopéramide",
    # Antihistaminiques
    "cetirizine": "Cétirizine",
    "loratadine": "Loratadine",
    # Antifongiques
    "fluconazol": "Fluconazole",
    "ketoconazol": "Kétoconazole",
}

# Patterns de parsing
DATE_PATTERNS = [
    r"\b(\d{1,2}[/\-\.]\d{1,2}[/\-\.]\d{2,4})\b",
    r"\b(\d{1,2}\s+(?:janvier|février|mars|avril|mai|juin|"
    r"juillet|août|septembre|octobre|novembre|décembre)\s+\d{4})\b",
]

DOSAGE_PATTERN   = r"(\d+(?:\.\d+)?)\s*(mg|ml|g|cp|comprimé|gélule|sachet)"
FREQUENCY_PATTERN = r"(\d+)\s*[x×]\s*(\d+)\s*(?:par\s+jour|/j|/jour)|"  \
                    r"(\d+)\s*fois\s*par\s*jour|"                          \
                    r"(matin|soir|nuit|midi|matin et soir)"
DURATION_PATTERN  = r"pendant\s+(\d+)\s*(jour|semaine|mois)|"  \
                    r"(\d+)\s*(j\b|jours?|semaines?)"


class PrescriptionParser:

    def parse(self, text: str) -> dict:
        """
        Parse le texte nettoyé d'une ordonnance et retourne un dict structuré.
        """
        return {
            "doctor_name":  self._extract_doctor(text),
            "patient_name": self._extract_patient(text),
            "date":         self._extract_date(text),
            "medications":  self._extract_medications(text),
            "warnings":     self._check_warnings(text),
        }

    def _extract_doctor(self, text: str) -> str | None:
        patterns = [
            r"Dr\.?\s+([A-ZÀ-Ü][a-zà-ü]+(?:\s+[A-ZÀ-Ü][a-zà-ü]+)*)",
            r"Docteur\s+([A-ZÀ-Ü][a-zà-ü]+(?:\s+[A-ZÀ-Ü][a-zà-ü]+)*)",
            r"Médecin\s*:\s*([A-ZÀ-Ü][a-zà-ü\s]+)",
        ]
        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                return m.group(1).strip()
        return None

    def _extract_patient(self, text: str) -> str | None:
        patterns = [
            r"(?:Patient|Nom|Pour)\s*:\s*([A-ZÀ-Ü][a-zà-ü]+(?:\s+[A-ZÀ-Ü][a-zà-ü]+)*)",
            r"(?:M\.|Mme\.?|Mlle\.?)\s+([A-ZÀ-Ü][a-zà-ü]+(?:\s+[A-ZÀ-Ü][a-zà-ü]+)*)",
        ]
        for p in patterns:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                return m.group(1).strip()
        return None

    def _extract_date(self, text: str) -> str | None:
        for p in DATE_PATTERNS:
            m = re.search(p, text, re.IGNORECASE)
            if m:
                return m.group(1)
        return None

    def _extract_medications(self, text: str) -> list[dict]:
        """
        Extrait les médicaments ligne par ligne.
        Chaque ligne est analysée pour nom, dosage, fréquence, durée.
        """
        medications = []
        lines = text.split("\n")

        for line in lines:
            line_lower = line.lower().strip()
            if not line_lower or len(line_lower) < 5:
                continue

            # Chercher un médicament connu
            med_name = None
            for key, canonical in KNOWN_MEDICATIONS.items():
                if key in line_lower:
                    med_name = canonical
                    break

            # Sinon, chercher un mot avec majuscule (probable nom de médicament)
            if not med_name:
                m = re.search(r"\b([A-Z][a-zà-ü]{3,})\b", line)
                if m and self._looks_like_medication(line):
                    med_name = m.group(1)

            if not med_name:
                continue

            dosage    = self._extract_dosage(line)
            frequency = self._extract_frequency(line)
            duration  = self._extract_duration(line)

            if med_name or dosage:
                medications.append({
                    "name":         med_name or "Médicament non identifié",
                    "dosage":       dosage,
                    "frequency":    frequency,
                    "duration":     duration,
                    "raw_line":     line.strip(),
                    "is_known":     med_name in KNOWN_MEDICATIONS.values(),
                })
        return medications

    def _extract_dosage(self, line: str) -> str | None:
        m = re.search(DOSAGE_PATTERN, line, re.IGNORECASE)
        return f"{m.group(1)} {m.group(2)}" if m else None

    def _extract_frequency(self, line: str) -> str | None:
        patterns = [
            (r"(\d+)\s*[x×]\s*par\s*/?\s*jour", lambda m: f"{m.group(1)}x par jour"),
            (r"(\d+)\s*[x×]\s*/?\s*jour", lambda m: f"{m.group(1)}x par jour"),
            (r"(\d+)\s*fois\s*/?\s*jour",       lambda m: f"{m.group(1)}x par jour"),
            (r"matin\s+et\s+soir",              lambda m: "2x par jour"),
            (r"3\s*fois",                       lambda m: "3x par jour"),
            (r"(\d+)\s*x\s*/?\s*(\d+)h",       lambda m: f"toutes les {m.group(2)}h"),
        ]
        for p, formatter in patterns:
            m = re.search(p, line, re.IGNORECASE)
            if m:
                return formatter(m)
        return None

    def _extract_duration(self, line: str) -> str | None:
        patterns = [
            (r"pendant\s+(\d+)\s*(jour|semaine|mois)",
             lambda m: f"{m.group(1)} {m.group(2)}s"),
            (r"(\d+)\s*jours?",  lambda m: f"{m.group(1)} jours"),
            (r"(\d+)\s*semaines?", lambda m: f"{m.group(1)} semaines"),
        ]
        for p, formatter in patterns:
            m = re.search(p, line, re.IGNORECASE)
            if m:
                return formatter(m)
        return None

    def _looks_like_medication(self, line: str) -> bool:
        """Heuristique : la ligne ressemble-t-elle à une prescription ?"""
        has_dosage = bool(re.search(r"\d+\s*(mg|ml|cp|g)\b", line, re.IGNORECASE))
        has_freq   = bool(re.search(r"\d+\s*[x×]|fois|matin|soir", line, re.IGNORECASE))
        return has_dosage or has_freq

    def _check_warnings(self, text: str) -> list[str]:
        """Génère des avertissements si des incohérences sont détectées."""
        warnings = []
        normalized = normalize_text(text)
        HIGH_DOSE = {"paracetamol": 1000, "ibuprofene": 800, "aspirine": 500}
        for med, max_dose in HIGH_DOSE.items():
            if med in normalized:
                m = re.search(r"(\d+)\s*mg", normalized)
                if m and int(m.group(1)) > max_dose:
                    warnings.append(
                        f"Dosage élevé de {med} détecté ({m.group(1)}mg). "
                        f"Vérifiez avec votre médecin."
                    )
        if re.search(r"(?i:allergi)", text):
            warnings.append("Mention d'allergie détectée. Vérifiez les contre-indications.")
        return warnings
