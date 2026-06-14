"""
CamerDoc — Utilitaires de traitement de texte
Utilisé par symptom_classifier et ocr_engine.
"""
import re
import unicodedata
import logging

logger = logging.getLogger(__name__)

# ─── Dictionnaire de synonymes médicaux ──────────────────────────────────────
SYMPTOM_SYNONYMS = {
    "fièvre":           ["temperature", "chaud", "chaleur", "febvre",
                         "j'ai chaud", "température élevée", "37", "38", "39", "40"],
    "maux de tête":     ["céphalée", "cephalee", "mal à la tête", "tête qui tourne",
                         "migraine", "mal de tête", "tete fait mal"],
    "vomissements":     ["vomir", "nausée", "nausee", "envie de vomir",
                         "je vomis", "vomi", "gerber"],
    "diarrhée":         ["selles liquides", "ventre qui coule", "colique",
                         "dérangement", "derangement", "aller aux toilettes souvent"],
    "frissons":         ["tremblements", "froid", "grelottements", "frigorifié",
                         "j'ai froid", "tremble"],
    "fatigue":          ["faiblesse", "épuisé", "epuise", "sans force",
                         "je suis fatigué", "pas d'énergie", "las"],
    "douleur abdominale":["mal au ventre", "ventre qui fait mal", "crampe",
                          "douleur estomac", "gastralgie"],
    "toux":             ["je tousse", "tousser", "toux sèche", "toux grasse",
                         "expectoration"],
    "essoufflement":    ["difficulté à respirer", "manque d'air", "dyspnée",
                         "respiration difficile", "pas d'air"],
    "éruption cutanée": ["boutons", "rougeurs", "plaques", "urticaire",
                         "taches sur la peau", "gratter"],
}

# ─── Mots vides médicaux ─────────────────────────────────────────────────────
STOP_WORDS = {
    "je", "j", "ai", "a", "un", "une", "des", "le", "la", "les",
    "de", "du", "en", "et", "ou", "mais", "donc", "or", "ni", "car",
    "me", "mon", "ma", "mes", "ce", "ça", "ca", "depuis", "il", "elle",
    "souffre", "ressens", "sens", "depuis", "environ", "peu", "très",
    "beaucoup", "vraiment", "suis", "avoir", "été",
}


def normalize_text(text: str) -> str:
    """
    Normalise le texte :
    - minuscules
    - suppression des accents
    - suppression ponctuation
    - espaces multiples
    """
    text = text.lower().strip()
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def expand_synonyms(text: str) -> str:
    """Remplace les synonymes par les termes canoniques."""
    for canonical, synonyms in SYMPTOM_SYNONYMS.items():
        for syn in synonyms:
            pattern = r"\b" + re.escape(normalize_text(syn)) + r"\b"
            text    = re.sub(pattern, normalize_text(canonical), text)
    return text


def remove_stop_words(tokens: list) -> list:
    """Supprime les mots vides d'une liste de tokens."""
    return [t for t in tokens if t not in STOP_WORDS and len(t) > 2]


def tokenize(text: str) -> list:
    """Tokenize un texte normalisé."""
    return text.split()


def full_preprocess(text: str) -> str:
    """
    Pipeline complet :
    normalize → expand_synonyms → remove_stop_words → rejoin
    """
    text   = normalize_text(text)
    text   = expand_synonyms(text)
    tokens = tokenize(text)
    tokens = remove_stop_words(tokens)
    return " ".join(tokens)


def extract_duration(text: str) -> int | None:
    """
    Extrait la durée en jours depuis le texte.
    Ex : 'depuis 3 jours' → 3
         'depuis une semaine' → 7
    """
    patterns = [
        (r"depuis\s+(\d+)\s+jour",    1),
        (r"depuis\s+(\d+)\s+semaine", 7),
        (r"depuis\s+(\d+)\s+heure",   0),
        (r"(\d+)\s+jour",             1),
        (r"(\d+)\s+semaine",          7),
    ]
    text_lower = text.lower()
    for pattern, multiplier in patterns:
        m = re.search(pattern, text_lower)
        if m:
            return int(m.group(1)) * multiplier if multiplier else 0
    DURATIONS = {
        "hier": 1, "aujourd": 0, "ce matin": 0,
        "une semaine": 7, "deux semaines": 14,
        "un mois": 30, "quelques jours": 3,
    }
    for phrase, days in DURATIONS.items():
        if phrase in text_lower:
            return days
    return None


def extract_severity(text: str) -> str:
    """
    Extrait le niveau de sévérité du texte.
    Retourne : 'mild' | 'moderate' | 'severe'
    """
    text_lower = normalize_text(text)
    SEVERE_KEYWORDS  = ["insupportable", "tres fort", "intense", "grave",
                        "fort", "horrible", "critique", "urgence"]
    MODERATE_KEYWORDS = ["modere", "moyen", "assez fort", "important",
                         "genant", "perturbant"]
    MILD_KEYWORDS    = ["leger", "petit", "faible", "peu", "legerement",
                        "un peu", "pas trop"]
    if any(k in text_lower for k in SEVERE_KEYWORDS):  return "severe"
    if any(k in text_lower for k in MODERATE_KEYWORDS): return "moderate"
    if any(k in text_lower for k in MILD_KEYWORDS):    return "mild"
    return "moderate"


def clean_ocr_text(text: str) -> str:
    """
    Nettoie le texte brut sorti de l'OCR.
    Corrige les erreurs courantes de reconnaissance.
    """
    corrections = {
        r"\bMq\b": "Mg",
        r"\bc9\b": "cp",
        r"\b0\b(?=\s*(mg|ml|cp))": "0",
        r"l(?=\d)": "1",
        r"O(?=\d)": "0",
        r"\bRx\b": "Rx",
    }
    for pattern, replacement in corrections.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)
    return text.strip()
