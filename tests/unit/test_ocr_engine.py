"""Tests unitaires — OCR Engine (ordonnances et résultats labo)."""
from django.test import TestCase


class TestPrescriptionParser(TestCase):

    def setUp(self):
        from ai_models.ocr_engine.parser import PrescriptionParser
        self.parser = PrescriptionParser()

    def test_extract_doctor_name_dr_format(self):
        text   = "Dr. MBOCK Jean\nSpécialiste en médecine interne"
        result = self.parser._extract_doctor(text)
        self.assertIsNotNone(result)
        self.assertIn("MBOCK", result)

    def test_extract_doctor_name_docteur_format(self):
        text   = "Docteur FOUDA Alice\nInfectiologue"
        result = self.parser._extract_doctor(text)
        self.assertIsNotNone(result)

    def test_extract_doctor_name_none_when_absent(self):
        result = self.parser._extract_doctor("Ordonnance médicale simple")
        self.assertIsNone(result)

    def test_extract_patient_name(self):
        text   = "Patient : KAMGA Paul\nAge : 35 ans"
        result = self.parser._extract_patient(text)
        self.assertIsNotNone(result)
        self.assertIn("KAMGA", result)

    def test_extract_date_slash_format(self):
        text   = "Yaoundé, le 15/06/2025"
        result = self.parser._extract_date(text)
        self.assertIsNotNone(result)
        self.assertIn("2025", result)

    def test_extract_date_dot_format(self):
        text   = "Date : 20.01.2025"
        result = self.parser._extract_date(text)
        self.assertIsNotNone(result)

    def test_extract_date_none_when_absent(self):
        result = self.parser._extract_date("Ordonnance sans date")
        self.assertIsNone(result)

    def test_extract_dosage_mg(self):
        result = self.parser._extract_dosage("Amoxicilline 500mg 3x/jour")
        self.assertIsNotNone(result)
        self.assertIn("500", result)
        self.assertIn("mg", result.lower())

    def test_extract_dosage_comprime(self):
        result = self.parser._extract_dosage("Coartem 2 comprimés 2x/jour")
        self.assertIsNotNone(result)

    def test_extract_frequency_3x(self):
        result = self.parser._extract_frequency("3x par jour")
        self.assertIsNotNone(result)
        self.assertIn("3", result)

    def test_extract_frequency_matin_soir(self):
        result = self.parser._extract_frequency("matin et soir")
        self.assertIsNotNone(result)
        self.assertIn("2", result)

    def test_extract_duration_jours(self):
        result = self.parser._extract_duration("pendant 5 jours")
        self.assertIsNotNone(result)
        self.assertIn("5", result)

    def test_extract_duration_semaines(self):
        result = self.parser._extract_duration("pendant 2 semaines")
        self.assertIsNotNone(result)
        self.assertIn("2", result)

    def test_extract_medications_coartem(self):
        text = "Coartem 80mg 2x par jour pendant 3 jours\nParacétamol 500mg 3x/jour"
        meds = self.parser._extract_medications(text)
        self.assertGreater(len(meds), 0)
        names = [m["name"].lower() for m in meds]
        self.assertTrue(any("coartem" in n for n in names))

    def test_warning_high_paracetamol_dose(self):
        text     = "Paracétamol 2000mg 3x/jour"
        warnings = self.parser._check_warnings(text)
        self.assertGreater(len(warnings), 0)

    def test_no_warning_normal_dose(self):
        text     = "Paracétamol 500mg 3x/jour"
        warnings = self.parser._check_warnings(text)
        self.assertEqual(len(warnings), 0)

    def test_full_parse_returns_all_keys(self):
        text   = "Dr. MBOCK Jean\nPatient : KAMGA Paul\n15/06/2025\nCoartem 80mg 2x/jour 3 jours"
        result = self.parser.parse(text)
        required = ["doctor_name", "patient_name", "date", "medications", "warnings"]
        for key in required:
            self.assertIn(key, result, f"Clé manquante : {key}")


class TestLabReferenceValues(TestCase):

    def test_all_params_have_min_max_unit_label(self):
        from ai_models.lab_analyzer.reference_values import LAB_REFERENCE_VALUES
        for key, val in LAB_REFERENCE_VALUES.items():
            self.assertIn("min",   val, f"min manquant dans {key}")
            self.assertIn("max",   val, f"max manquant dans {key}")
            self.assertIn("unit",  val, f"unit manquant dans {key}")
            self.assertIn("label", val, f"label manquant dans {key}")

    def test_min_always_less_or_equal_max(self):
        from ai_models.lab_analyzer.reference_values import LAB_REFERENCE_VALUES
        for key, val in LAB_REFERENCE_VALUES.items():
            self.assertLessEqual(
                val["min"], val["max"],
                f"min > max pour {key}: {val['min']} > {val['max']}")

    def test_hemoglobine_homme_normal(self):
        from ai_models.lab_analyzer.reference_values import get_status
        self.assertEqual(get_status("hemoglobine", 15.0, "homme"), "normal")

    def test_hemoglobine_femme_low(self):
        from ai_models.lab_analyzer.reference_values import get_status
        self.assertEqual(get_status("hemoglobine", 10.0, "femme"), "low")

    def test_hemoglobine_homme_high(self):
        from ai_models.lab_analyzer.reference_values import get_status
        self.assertEqual(get_status("hemoglobine", 20.0, "homme"), "high")

    def test_glycemie_normal(self):
        from ai_models.lab_analyzer.reference_values import get_status
        self.assertEqual(get_status("glycemie_jeun", 0.90), "normal")

    def test_glycemie_high(self):
        from ai_models.lab_analyzer.reference_values import get_status
        self.assertEqual(get_status("glycemie_jeun", 2.5), "high")

    def test_glycemie_low(self):
        from ai_models.lab_analyzer.reference_values import get_status
        self.assertEqual(get_status("glycemie_jeun", 0.5), "low")

    def test_crp_high(self):
        from ai_models.lab_analyzer.reference_values import get_status
        self.assertEqual(get_status("crp", 50.0), "high")

    def test_unknown_parameter_returns_unknown(self):
        from ai_models.lab_analyzer.reference_values import get_status
        self.assertEqual(get_status("param_inconnu", 99.9), "unknown")

    def test_interpretation_normal(self):
        from ai_models.lab_analyzer.reference_values import get_interpretation
        self.assertEqual(get_interpretation("hemoglobine", "normal"), "Normal")

    def test_interpretation_low_hemoglobin(self):
        from ai_models.lab_analyzer.reference_values import get_interpretation
        msg = get_interpretation("hemoglobine", "low")
        self.assertIn("anémie", msg.lower())

    def test_interpretation_high_glycemie(self):
        from ai_models.lab_analyzer.reference_values import get_interpretation
        msg = get_interpretation("glycemie_jeun", "high")
        self.assertIn("diabète", msg.lower())


class TestLabParser(TestCase):

    def test_extract_values_from_text(self):
        from ai_models.lab_analyzer.parser import LabParser
        parser = LabParser()
        text   = "Hémoglobine : 9.5 g/dL\nGlycémie : 1.8 g/L\nPlaquettes : 120 G/L"
        values = parser._extract_values(text)
        self.assertGreater(len(values), 0)
        param_names = [v["parameter"] for v in values]
        self.assertTrue(any("hemoglobine" in p for p in param_names))

    def test_summary_all_normal(self):
        from ai_models.lab_analyzer.parser import LabParser
        parser = LabParser()
        values = [{
            "parameter": "hemoglobine", "label": "Hémoglobine",
            "value": 14.5, "unit": "g/dL", "status": "normal",
            "interpretation": "Normal",
            "reference": {"min": 13.0, "max": 17.5, "unit": "g/dL"},
        }]
        summary = parser._generate_summary(values, [])
        self.assertIn("normal", summary.lower())

    def test_summary_with_alerts(self):
        from ai_models.lab_analyzer.parser import LabParser
        parser = LabParser()
        values = [{
            "parameter": "hemoglobine", "label": "Hémoglobine",
            "value": 8.0, "unit": "g/dL", "status": "low",
            "interpretation": "Anémie possible.",
            "reference": {"min": 12.0, "max": 16.0, "unit": "g/dL"},
        }]
        alerts  = [values[0]]
        summary = parser._generate_summary(values, alerts)
        self.assertIn("anormal", summary.lower())

    def test_no_values_returns_helpful_message(self):
        from ai_models.lab_analyzer.parser import LabParser
        parser  = LabParser()
        summary = parser._generate_summary([], [])
        self.assertIn("aucune", summary.lower())
