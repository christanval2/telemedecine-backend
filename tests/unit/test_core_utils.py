"""Tests unitaires — Utilitaires core."""
import pytest
from django.test import TestCase


class TestHelpers(TestCase):

    def test_format_phone_9_digits(self):
        from core.utils.helpers import format_phone
        self.assertEqual(format_phone("699000001"), "+237699000001")

    def test_format_phone_with_237_prefix(self):
        from core.utils.helpers import format_phone
        self.assertEqual(format_phone("237699000001"), "+237699000001")

    def test_format_phone_with_plus(self):
        from core.utils.helpers import format_phone
        self.assertEqual(format_phone("+237699000001"), "+237699000001")

    def test_mask_phone(self):
        from core.utils.helpers import mask_phone
        result = mask_phone("+237699000001")
        self.assertIn("****", result)
        self.assertTrue(result.startswith("+237"))

    def test_truncate_text_short(self):
        from core.utils.helpers import truncate_text
        text = "Bonjour"
        self.assertEqual(truncate_text(text, 100), text)

    def test_truncate_text_long(self):
        from core.utils.helpers import truncate_text
        text   = "A" * 200
        result = truncate_text(text, 50)
        self.assertEqual(len(result), 50)
        self.assertTrue(result.endswith("..."))

    def test_is_cameroonian_phone_valid(self):
        from core.utils.helpers import is_cameroonian_phone
        self.assertTrue(is_cameroonian_phone("+237699000001"))
        self.assertTrue(is_cameroonian_phone("+237670000001"))

    def test_is_cameroonian_phone_invalid(self):
        from core.utils.helpers import is_cameroonian_phone
        self.assertFalse(is_cameroonian_phone("+33612345678"))
        self.assertFalse(is_cameroonian_phone("12345"))

    def test_bytes_to_mb(self):
        from core.utils.helpers import bytes_to_mb
        self.assertEqual(bytes_to_mb(1048576), 1.0)
        self.assertEqual(bytes_to_mb(524288), 0.5)


class TestGenerators(TestCase):

    def test_generate_otp_length(self):
        from core.utils.generators import generate_otp
        otp = generate_otp()
        self.assertEqual(len(otp), 6)
        self.assertTrue(otp.isdigit())

    def test_generate_otp_unique(self):
        from core.utils.generators import generate_otp
        otps = {generate_otp() for _ in range(100)}
        # Pas tous identiques (probabilité infime que 100 OTP soient identiques)
        self.assertGreater(len(otps), 1)

    def test_generate_transaction_ref_format(self):
        from core.utils.generators import generate_transaction_ref
        ref   = generate_transaction_ref()
        parts = ref.split("-")
        self.assertEqual(parts[0], "TXN")
        self.assertEqual(len(parts), 3)

    def test_generate_transaction_ref_unique(self):
        from core.utils.generators import generate_transaction_ref
        refs = {generate_transaction_ref() for _ in range(50)}
        self.assertEqual(len(refs), 50)

    def test_generate_order_number_format(self):
        from core.utils.generators import generate_order_number
        num = generate_order_number()
        self.assertTrue(num.startswith("ORD-"))

    def test_generate_invoice_number_format(self):
        from core.utils.generators import generate_invoice_number
        num = generate_invoice_number()
        self.assertTrue(num.startswith("INV-"))


class TestValidators(TestCase):

    def test_valid_cameroonian_phone(self):
        from core.validators.phone import validate_cameroonian_phone
        # Ne doit pas lever d'exception
        validate_cameroonian_phone("+237699000001")
        validate_cameroonian_phone("+237670000001")

    def test_invalid_phone_raises(self):
        from core.validators.phone import validate_cameroonian_phone
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            validate_cameroonian_phone("12345")
        with self.assertRaises(ValidationError):
            validate_cameroonian_phone("+33612345678")

    def test_valid_blood_type(self):
        from core.validators.medical import validate_blood_type
        for bt in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]:
            validate_blood_type(bt)

    def test_invalid_blood_type_raises(self):
        from core.validators.medical import validate_blood_type
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            validate_blood_type("C+")
        with self.assertRaises(ValidationError):
            validate_blood_type("invalid")

    def test_valid_license_number(self):
        from core.validators.medical import validate_license_number
        validate_license_number("CM-MED-2024-001")
        validate_license_number("CM-PHARM-2024-001")

    def test_invalid_license_number_raises(self):
        from core.validators.medical import validate_license_number
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            validate_license_number("INVALID-123")
        with self.assertRaises(ValidationError):
            validate_license_number("12345")


class TestPagination(TestCase):

    def test_standard_pagination_page_size(self):
        from core.pagination.custom import StandardPagination, SmallPagination, LargePagination
        self.assertEqual(StandardPagination.page_size, 20)
        self.assertEqual(SmallPagination.page_size, 10)
        self.assertEqual(LargePagination.page_size, 50)

    def test_pagination_max_page_size(self):
        from core.pagination.custom import StandardPagination
        self.assertEqual(StandardPagination.max_page_size, 100)


class TestMedicalRecordsUtils(TestCase):

    def test_vital_status_normal_bp(self):
        from apps.medical_records.utils import get_vital_status
        self.assertEqual(get_vital_status("systolic_bp", 120), "normal")
        self.assertEqual(get_vital_status("diastolic_bp", 80), "normal")

    def test_vital_status_high_bp(self):
        from apps.medical_records.utils import get_vital_status
        self.assertEqual(get_vital_status("systolic_bp", 145), "high")
        self.assertEqual(get_vital_status("diastolic_bp", 95), "high")

    def test_vital_status_low_bp(self):
        from apps.medical_records.utils import get_vital_status
        self.assertEqual(get_vital_status("systolic_bp", 85), "low")

    def test_vital_status_unknown_param(self):
        from apps.medical_records.utils import get_vital_status
        self.assertEqual(get_vital_status("unknown_param", 99), "unknown")

    def test_bmi_normal(self):
        from apps.medical_records.utils import calculate_bmi
        result = calculate_bmi(70, 175)
        self.assertAlmostEqual(result["bmi"], 22.9, delta=0.2)
        self.assertIn("normal", result["category"].lower())

    def test_bmi_overweight(self):
        from apps.medical_records.utils import calculate_bmi
        result = calculate_bmi(85, 170)
        self.assertIn("surpoids", result["category"].lower())

    def test_bmi_obese(self):
        from apps.medical_records.utils import calculate_bmi
        result = calculate_bmi(110, 170)
        self.assertIn("obésité", result["category"].lower())

    def test_bmi_none_on_missing_data(self):
        from apps.medical_records.utils import calculate_bmi
        result = calculate_bmi(0, 175)
        self.assertIsNone(result["bmi"])
