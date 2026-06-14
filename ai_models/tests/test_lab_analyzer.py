"""Tests — Analyseur de résultats de laboratoire."""
import pytest
from ai_models.lab_analyzer.reference_values import (
    LAB_REFERENCE_VALUES, get_status, get_interpretation
)


class TestReferenceValues:

    def test_all_entries_have_required_keys(self):
        for key, val in LAB_REFERENCE_VALUES.items():
            assert "min"   in val, f"min manquant pour {key}"
            assert "max"   in val, f"max manquant pour {key}"
            assert "unit"  in val, f"unit manquant pour {key}"
            assert "label" in val, f"label manquant pour {key}"

    def test_min_less_than_max(self):
        for key, val in LAB_REFERENCE_VALUES.items():
            assert val["min"] <= val["max"], \
                f"min > max pour {key}: {val['min']} > {val['max']}"

    def test_hemoglobine_homme_normal(self):
        assert get_status("hemoglobine", 15.0, "homme") == "normal"

    def test_hemoglobine_femme_low(self):
        assert get_status("hemoglobine", 10.0, "femme") == "low"

    def test_glycemie_high(self):
        assert get_status("glycemie_jeun", 2.5) == "high"

    def test_glycemie_normal(self):
        assert get_status("glycemie_jeun", 0.9) == "normal"

    def test_crp_high(self):
        assert get_status("crp", 50.0) == "high"

    def test_unknown_parameter(self):
        assert get_status("parametre_inconnu", 99.9) == "unknown"


class TestGetInterpretation:

    def test_hemoglobine_low_message(self):
        msg = get_interpretation("hemoglobine", "low")
        assert "anémie" in msg.lower() or "médecin" in msg.lower()

    def test_glycemie_high_message(self):
        msg = get_interpretation("glycemie_jeun", "high")
        assert "diabète" in msg.lower() or "glycémie" in msg.lower()

    def test_normal_status_returns_normal(self):
        msg = get_interpretation("hemoglobine", "normal")
        assert msg == "Normal"

    def test_unknown_status(self):
        msg = get_interpretation("parametre_inconnu", "high")
        assert "médecin" in msg.lower()


class TestLabParser:

    def test_extract_values_from_text(self):
        from ai_models.lab_analyzer.parser import LabParser
        parser = LabParser()
        # Test le parsing de texte direct (sans image)
        text   = "Hémoglobine : 9.5 g/dL\nGlycémie : 1.8 g/L\nPlaquettes : 120 G/L"
        values = parser._extract_values(text)
        names  = [v["parameter"] for v in values]
        assert any("hemoglobine" in n for n in names)
        assert any("glycemie"    in n for n in names)

    def test_generate_summary_all_normal(self):
        from ai_models.lab_analyzer.parser import LabParser
        parser = LabParser()
        values = [
            {"parameter": "hemoglobine", "label": "Hémoglobine",
             "value": 14.5, "unit": "g/dL", "status": "normal",
             "interpretation": "Normal",
             "reference": {"min": 13.0, "max": 17.5, "unit": "g/dL"}}
        ]
        summary = parser._generate_summary(values, [])
        assert "normal" in summary.lower()

    def test_generate_summary_with_alerts(self):
        from ai_models.lab_analyzer.parser import LabParser
        parser  = LabParser()
        values  = [
            {"parameter": "hemoglobine", "label": "Hémoglobine",
             "value": 8.0, "unit": "g/dL", "status": "low",
             "interpretation": "Anémie possible.",
             "reference": {"min": 12.0, "max": 16.0, "unit": "g/dL"}}
        ]
        alerts  = [values[0]]
        summary = parser._generate_summary(values, alerts)
        assert "anormal" in summary.lower() or "hémoglobine" in summary.lower()
