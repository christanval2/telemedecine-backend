"""
CamerDoc — Liste des maladies et leurs métadonnées
"""

DISEASES = [
    {
        "id":          0,
        "name":        "paludisme_simple",
        "label":       "Paludisme simple",
        "icd10":       "B50",
        "urgency":     "yellow",
        "symptoms":    ["fièvre", "frissons", "maux de tête", "vomissements",
                        "fatigue", "sueurs", "douleurs musculaires"],
        "first_aid":   "Consultez un médecin rapidement. Évitez l'automédication. "
                       "Hydratez-vous. Prenez du paracétamol pour la fièvre.",
        "specialist":  "Médecin généraliste / Infectiologue",
    },
    {
        "id":          1,
        "name":        "paludisme_grave",
        "label":       "Paludisme grave",
        "icd10":       "B50.0",
        "urgency":     "critical",
        "symptoms":    ["fièvre très élevée", "convulsions", "confusion",
                        "perte de conscience", "vomissements intenses"],
        "first_aid":   "URGENCE. Rendez-vous immédiatement aux urgences.",
        "specialist":  "Urgences / Réanimation",
    },
    {
        "id":          2,
        "name":        "typhoide",
        "label":       "Fièvre typhoïde",
        "icd10":       "A01.0",
        "urgency":     "yellow",
        "symptoms":    ["fièvre prolongée", "maux de tête", "diarrhée",
                        "douleur abdominale", "fatigue", "perte d'appétit"],
        "first_aid":   "Consultez un médecin. Hydratez-vous bien. "
                       "Évitez les aliments crus.",
        "specialist":  "Médecin généraliste / Infectiologue",
    },
    {
        "id":          3,
        "name":        "cholera",
        "label":       "Choléra",
        "icd10":       "A00",
        "urgency":     "red",
        "symptoms":    ["diarrhée aqueuse abondante", "vomissements",
                        "déshydratation sévère", "crampes musculaires"],
        "first_aid":   "URGENT. Réhydratation orale immédiate. "
                       "Consultez un médecin d'urgence.",
        "specialist":  "Urgences",
    },
    {
        "id":          4,
        "name":        "grippe",
        "label":       "Grippe",
        "icd10":       "J10",
        "urgency":     "green",
        "symptoms":    ["fièvre soudaine", "toux", "maux de tête",
                        "douleurs musculaires", "fatigue", "frissons"],
        "first_aid":   "Repos, hydratation, paracétamol. "
                       "Consultez si fièvre > 39°C ou dyspnée.",
        "specialist":  "Médecin généraliste",
    },
    {
        "id":          5,
        "name":        "covid19",
        "label":       "COVID-19",
        "icd10":       "U07.1",
        "urgency":     "yellow",
        "symptoms":    ["fièvre", "toux sèche", "fatigue", "perte d'odorat",
                        "perte de goût", "difficultés respiratoires"],
        "first_aid":   "Isolement immédiat. Consultez un médecin. "
                       "Test PCR/Antigénique recommandé.",
        "specialist":  "Médecin généraliste",
    },
    {
        "id":          6,
        "name":        "pneumonie",
        "label":       "Pneumonie",
        "icd10":       "J18",
        "urgency":     "red",
        "symptoms":    ["toux avec expectorations", "fièvre", "frissons",
                        "douleur thoracique", "difficultés respiratoires"],
        "first_aid":   "Consultez un médecin rapidement. "
                       "Si difficultés respiratoires sévères : urgences.",
        "specialist":  "Pneumologue / Médecin généraliste",
    },
    {
        "id":          7,
        "name":        "meningite",
        "label":       "Méningite",
        "icd10":       "G03",
        "urgency":     "critical",
        "symptoms":    ["fièvre élevée soudaine", "raideur de la nuque",
                        "maux de tête intenses", "vomissements",
                        "sensibilité à la lumière", "pétéchies"],
        "first_aid":   "URGENCE ABSOLUE. Appelez le 15 ou rendez-vous "
                       "immédiatement aux urgences.",
        "specialist":  "Urgences / Neurologie",
    },
    {
        "id":          8,
        "name":        "tuberculose",
        "label":       "Tuberculose",
        "icd10":       "A15",
        "urgency":     "yellow",
        "symptoms":    ["toux persistante > 3 semaines", "hémoptysie",
                        "perte de poids", "sueurs nocturnes",
                        "fièvre légère", "fatigue chronique"],
        "first_aid":   "Consultez un médecin. Portez un masque. "
                       "Évitez les contacts proches.",
        "specialist":  "Pneumologue / Centre antituberculeux",
    },
    {
        "id":          9,
        "name":        "hepatite_a",
        "label":       "Hépatite A",
        "icd10":       "B15",
        "urgency":     "yellow",
        "symptoms":    ["jaunisse", "fatigue", "nausées",
                        "douleur abdominale droite", "urines foncées",
                        "fièvre légère"],
        "first_aid":   "Repos, hydratation. Évitez l'alcool. "
                       "Consultez un médecin.",
        "specialist":  "Gastro-entérologue / Médecin généraliste",
    },
    {
        "id":          10,
        "name":        "hepatite_b",
        "label":       "Hépatite B",
        "icd10":       "B16",
        "urgency":     "yellow",
        "symptoms":    ["fatigue chronique", "jaunisse", "douleur abdominale",
                        "nausées", "perte d'appétit"],
        "first_aid":   "Consultez un médecin. Bilan sanguin nécessaire. "
                       "Évitez l'alcool.",
        "specialist":  "Gastro-entérologue / Hépatologue",
    },
    {
        "id":          11,
        "name":        "diarrhee_aigue",
        "label":       "Diarrhée aiguë",
        "icd10":       "A09",
        "urgency":     "green",
        "symptoms":    ["selles liquides fréquentes", "crampes abdominales",
                        "nausées", "légère fièvre"],
        "first_aid":   "Réhydratation orale (SRO). Régime BRAT "
                       "(bananes, riz, pommes, toast). "
                       "Consultez si > 3 jours ou sang dans les selles.",
        "specialist":  "Médecin généraliste",
    },
    {
        "id":          12,
        "name":        "dysenterie",
        "label":       "Dysenterie",
        "icd10":       "A06",
        "urgency":     "red",
        "symptoms":    ["diarrhée sanglante", "crampes sévères",
                        "fièvre élevée", "ténesme"],
        "first_aid":   "Consultez un médecin rapidement. Réhydratation. "
                       "Ne prenez pas d'antidiarrhéiques sans avis médical.",
        "specialist":  "Médecin généraliste / Infectiologue",
    },
    {
        "id":          13,
        "name":        "hypertension",
        "label":       "Hypertension artérielle",
        "icd10":       "I10",
        "urgency":     "yellow",
        "symptoms":    ["maux de tête matinaux", "vision floue",
                        "bourdonnements", "saignements de nez",
                        "palpitations", "essoufflement"],
        "first_aid":   "Mesurez votre tension. Reposez-vous. "
                       "Consultez un médecin.",
        "specialist":  "Cardiologue / Médecin généraliste",
    },
    {
        "id":          14,
        "name":        "diabete",
        "label":       "Diabète",
        "icd10":       "E11",
        "urgency":     "yellow",
        "symptoms":    ["soif excessive", "urines fréquentes", "fatigue",
                        "vision floue", "cicatrisation lente",
                        "perte de poids inexpliquée"],
        "first_aid":   "Mesurez votre glycémie. Consultez un médecin. "
                       "Contrôlez votre alimentation.",
        "specialist":  "Endocrinologue / Médecin généraliste",
    },
    {
        "id":          15,
        "name":        "appendicite",
        "label":       "Appendicite",
        "icd10":       "K37",
        "urgency":     "critical",
        "symptoms":    ["douleur fosse iliaque droite", "fièvre",
                        "nausées", "vomissements",
                        "douleur qui s'aggrave"],
        "first_aid":   "URGENCE CHIRURGICALE. Ne mangez pas. "
                       "Rendez-vous aux urgences immédiatement.",
        "specialist":  "Urgences / Chirurgie",
    },
    {
        "id":          16,
        "name":        "anemie",
        "label":       "Anémie",
        "icd10":       "D64",
        "urgency":     "yellow",
        "symptoms":    ["pâleur", "fatigue intense", "essoufflement",
                        "palpitations", "vertiges",
                        "mains et pieds froids"],
        "first_aid":   "Consultez un médecin. Bilan sanguin (NFS). "
                       "Alimentation riche en fer.",
        "specialist":  "Hématologue / Médecin généraliste",
    },
    {
        "id":          17,
        "name":        "infection_urinaire",
        "label":       "Infection urinaire",
        "icd10":       "N39.0",
        "urgency":     "yellow",
        "symptoms":    ["brûlures à la miction", "urines fréquentes",
                        "urines troubles", "douleur pelvienne",
                        "légère fièvre"],
        "first_aid":   "Buvez beaucoup d'eau. Consultez un médecin "
                       "pour un ECBU et antibiotiques.",
        "specialist":  "Médecin généraliste / Urologue",
    },
    {
        "id":          18,
        "name":        "conjonctivite",
        "label":       "Conjonctivite",
        "icd10":       "H10",
        "urgency":     "green",
        "symptoms":    ["yeux rouges", "sécrétions oculaires",
                        "démangeaisons oculaires", "larmoiement",
                        "sensation de sable dans les yeux"],
        "first_aid":   "Lavez-vous les mains fréquemment. "
                       "Nettoyez les yeux avec du sérum physiologique. "
                       "Consultez un médecin.",
        "specialist":  "Ophtalmologue / Médecin généraliste",
    },
    {
        "id":          19,
        "name":        "angine",
        "label":       "Angine",
        "icd10":       "J03",
        "urgency":     "green",
        "symptoms":    ["gorge douloureuse", "difficulté à avaler",
                        "fièvre", "ganglions gonflés",
                        "plaques blanches gorge"],
        "first_aid":   "Consultez un médecin. Test rapide angine "
                       "recommandé. Gargarismes eau salée.",
        "specialist":  "Médecin généraliste / ORL",
    },
]

DISEASE_NAMES = [d["name"] for d in DISEASES]
DISEASE_LABELS = {d["name"]: d["label"] for d in DISEASES}
DISEASE_BY_ID  = {d["id"]: d for d in DISEASES}

NUM_CLASSES = len(DISEASES)
