"""
Tests — OCR Engine (ordonnances)
"""
import pytest
from ai_models.ocr_engine.parser import PrescriptionParser
from ai_models.utils.text_utils import clean_ocr_text


class TestPrescriptionParser:

    def setup_method(self):
        self.parser = PrescriptionParser()

    def test_extract_doctor_name(self):
        text = "Dr. MBOCK Jean\nPatient: KAMGA Paul"
        result = self.parser._extract_doctor(text)
        assert result is not None
        assert "MBOCK" in result or "Jean" in result

    def test_extract_patient_name(self):
        text = "Dr. MBOCK Jean\nPatient: KAMGA Paul\nCoartem 80mg 2x/jour pendant 3 jours"
        result = self.parser._extract_patient(text)
        assert result is not None

    def test_extract_date(self):
        text = "Yaoundé, le 15/06/2025\nCoartem 80mg"
        result = self.parser._extract_date(text)
        assert result is not None
        assert "2025" in result or "06" in result

    def test_extract_medications_coartem(self):
        text = "Coartem 80mg 2x par jour pendant 3 jours\nParacetamol 500mg 3x/jour"
        result = self.parser._extract_medications(text)
        assert len(result) >= 1
        names = [m["name"].lower() for m in result]
        assert any("coartem" in n for n in names)

    def test_extract_dosage(self):
        result = self.parser._extract_dosage("Amoxicilline 500mg 3x/jour")
        assert result is not None
        assert "500" in result
        assert "mg" in result.lower()

    def test_extract_frequency_3x(self):
        result = self.parser._extract_frequency("3x par jour")
        assert result is not None
        assert "3" in result

    def test_extract_duration(self):
        result = self.parser._extract_duration("pendant 5 jours")
        assert result is not None
        assert "5" in result

    def test_warnings_high_dose(self):
        text = "Paracetamol 2000mg 3x/jour"
        warnings = self.parser._check_warnings(text)
        assert len(warnings) > 0

    def test_clean_ocr_text(self):
        dirty = "C0artem  80mg\n\n\nparacetam0l"
        result = clean_ocr_text(dirty)
        assert "  " not in result


class TestLabParser:

    def test_reference_values_structure(self):
        from ai_models.lab_analyzer.reference_values import LAB_REFERENCE_VALUES
        for key, val in LAB_REFERENCE_VALUES.items():
            assert "min" in val
            assert "max" in val
            assert "unit" in val
            assert "label" in val

    def test_get_status_normal(self):
        from ai_models.lab_analyzer.reference_values import get_status
        assert get_status("hemoglobine", 14.5, "homme") == "normal"

    def test_get_status_low(self):
        from ai_models.lab_analyzer.reference_values import get_status
        assert get_status("hemoglobine", 10.0, "femme") == "low"

    def test_get_status_high(self):
        from ai_models.lab_analyzer.reference_values import get_status
        assert get_status("glycemie_jeun", 2.5) == "high"
