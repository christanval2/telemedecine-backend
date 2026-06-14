"""
Tests d'intégration — Flux complet de consultation
Patient → Recherche médecin → RDV → Consultation → Ordonnance → Avis
"""
import pytest
from rest_framework.test import APIClient
from django.utils import timezone
from datetime import timedelta
from unittest.mock import patch


def make_patient(phone="+237699851001"):
    from apps.users.models import Role, User
    from apps.patients.models import PatientProfile
    r, _ = Role.objects.get_or_create(name="patient")
    u = User.objects.create_user(
        phone=phone, password="pass",
        role=r, is_active=True, is_verified=True)
    p, _ = PatientProfile.objects.update_or_create(
        user=u, defaults={"first_name": "Test", "last_name": "Patient"})
    return u, p


def make_doctor(phone="+237699851002"):
    from apps.users.models import Role, User
    from apps.doctors.models import DoctorProfile, Specialty
    r, _ = Role.objects.get_or_create(name="doctor")
    u = User.objects.create_user(
        phone=phone, password="pass",
        role=r, is_active=True, is_verified=True)
    s, _ = Specialty.objects.get_or_create(name="Médecine générale")
    d, _ = DoctorProfile.objects.update_or_create(
        user=u,
        defaults={
            "first_name": "Jean", "last_name": "MBOCK",
            "license_number": f"CM-MED-FLOW-{phone[-3:]}",
            "specialty": s, "is_verified": True,
            "consultation_fee": 5000, "city": "Yaoundé",
        })
    return u, d


@pytest.mark.django_db
class TestFullConsultationFlow:

    def setup_method(self):
        self.client = APIClient()
        self.patient_user, self.patient = make_patient()
        self.doctor_user,  self.doctor  = make_doctor()
        self.tomorrow = (timezone.now().date() + timedelta(days=1)).isoformat()

    def test_patient_books_appointment(self):
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.post("/api/v1/consultations/appointments/create/", {
            "doctor":           self.doctor.id,
            "appointment_date": self.tomorrow,
            "start_time":       "09:00:00",
            "type":             "chat",
            "reason":           "Fièvre depuis 3 jours avec frissons",
        })
        assert res.status_code == 201
        assert res.data["status"] == "pending"
        assert res.data["doctor"]  == self.doctor.id

    def test_full_consultation_lifecycle(self):
        """
        Flux complet :
        1. Patient prend RDV
        2. Patient voit son RDV dans la liste
        3. Médecin démarre la consultation
        4. Médecin remplit le dossier
        5. Médecin crée une ordonnance
        6. Médecin termine la consultation
        7. Patient laisse un avis
        8. Note du médecin mise à jour
        """
        # ── 1. Patient prend RDV ────────────────────────────────────────────
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.post("/api/v1/consultations/appointments/create/", {
            "doctor":           self.doctor.id,
            "appointment_date": self.tomorrow,
            "start_time":       "10:00:00",
            "type":             "chat",
            "reason":           "Paludisme suspecté",
        })
        assert res.status_code == 201
        appt_id = res.data["id"]

        # ── 2. Patient voit son RDV ─────────────────────────────────────────
        res = self.client.get("/api/v1/consultations/appointments/")
        assert res.status_code == 200
        appt_ids = [a["id"] for a in res.data.get("results", res.data)]
        assert appt_id in appt_ids

        # ── 3. Médecin démarre la consultation ──────────────────────────────
        self.client.force_authenticate(user=self.doctor_user)
        res = self.client.post(
            f"/api/v1/consultations/appointments/{appt_id}/start/")
        assert res.status_code == 201
        consult_id = res.data["id"]
        assert res.data["status"] == "in_progress"

        # ── 4. Médecin remplit le dossier médical ───────────────────────────
        res = self.client.patch(f"/api/v1/consultations/{consult_id}/", {
            "chief_complaint":  "Fièvre à 39°C depuis 3 jours, frissons, céphalées",
            "symptoms_noted":   "Fièvre, frissons, maux de tête, asthénie",
            "physical_exam":    "PA 120/80, FC 95bpm, T° 38.9°C. Splénomégalie légère.",
            "diagnosis":        "Paludisme simple à P. falciparum",
            "treatment_plan":   "Coartem 80mg 2cp matin et soir pendant 3 jours",
            "doctor_notes":     "Patient en bon état général. Suivi à J3.",
            "follow_up_needed": True,
            "follow_up_date":   (timezone.now().date() + timedelta(days=3)).isoformat(),
        })
        assert res.status_code == 200
        assert res.data["diagnosis"] == "Paludisme simple à P. falciparum"

        # ── 5. Médecin crée une ordonnance ──────────────────────────────────
        from apps.prescriptions.models import Medication
        med, _ = Medication.objects.get_or_create(
            name_commercial="Coartem",
            defaults={"category": "Antipaludéen"})
        res = self.client.post("/api/v1/prescriptions/create/", {
            "consultation": consult_id,
            "patient":      self.patient.id,
            "notes":        "Prendre avec de la nourriture",
            "valid_until":  (timezone.now().date() + timedelta(days=30)).isoformat(),
            "items": [
                {
                    "medication":      med.id,
                    "medication_name": "Coartem",
                    "dosage":          "80mg",
                    "frequency":       "2x par jour",
                    "duration_days":   3,
                    "quantity":        6,
                    "route":           "oral",
                    "special_instructions": "Prendre avec un repas riche en graisses",
                }
            ],
        }, format="json")
        assert res.status_code == 201
        assert res.data["prescription_number"].startswith("RX-")
        presc_id = res.data["id"]

        # ── 6. Médecin termine la consultation ──────────────────────────────
        res = self.client.post(f"/api/v1/consultations/{consult_id}/end/")
        assert res.status_code == 200
        assert res.data["status"]           == "completed"
        assert res.data["duration_minutes"] is not None

        # ── 7. Patient voit l'ordonnance ────────────────────────────────────
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.get("/api/v1/prescriptions/")
        assert res.status_code == 200
        presc_ids = [p["id"] for p in res.data.get("results", res.data)]
        assert presc_id in presc_ids

        # ── 8. Patient laisse un avis ───────────────────────────────────────
        res = self.client.post("/api/v1/consultations/reviews/", {
            "consultation": consult_id,
            "doctor":       self.doctor.id,
            "rating":       5,
            "comment":      "Excellent médecin, très professionnel et attentif.",
            "is_anonymous": False,
        })
        assert res.status_code == 201
        assert res.data["rating"] == 5

        # ── 9. Vérifier la note du médecin mise à jour ──────────────────────
        self.doctor.refresh_from_db()
        assert float(self.doctor.average_rating) == 5.0
        assert self.doctor.total_reviews == 1

    def test_cancel_appointment(self):
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.post("/api/v1/consultations/appointments/create/", {
            "doctor":           self.doctor.id,
            "appointment_date": self.tomorrow,
            "start_time":       "11:00:00",
            "type":             "video",
            "reason":           "Test annulation",
        })
        assert res.status_code == 201
        appt_id = res.data["id"]

        res = self.client.post(
            f"/api/v1/consultations/appointments/{appt_id}/cancel/",
            {"reason": "Indisponible ce jour-là"})
        assert res.status_code == 200

        from apps.consultations.models import Appointment
        appt = Appointment.objects.get(id=appt_id)
        assert appt.status == "cancelled"
        assert appt.cancelled_by == "patient"

    def test_doctor_sees_appointment_list(self):
        self.client.force_authenticate(user=self.patient_user)
        self.client.post("/api/v1/consultations/appointments/create/", {
            "doctor":           self.doctor.id,
            "appointment_date": self.tomorrow,
            "start_time":       "14:00:00",
            "type":             "chat",
        })

        self.client.force_authenticate(user=self.doctor_user)
        res = self.client.get("/api/v1/consultations/appointments/")
        assert res.status_code == 200
        assert len(res.data.get("results", res.data)) >= 1

    def test_patient_cannot_start_consultation(self):
        from apps.consultations.models import Appointment
        appt = Appointment.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            appointment_date=timezone.now().date() + timedelta(days=1),
            start_time="15:00:00",
            type="chat",
            status="confirmed",
        )
        self.client.force_authenticate(user=self.patient_user)
        res = self.client.post(
            f"/api/v1/consultations/appointments/{appt.id}/start/")
        assert res.status_code == 403
