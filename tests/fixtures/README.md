# 📦 Fixtures CamerDoc — Tests

Les fixtures sont des données de test prêtes à l'emploi.
Elles permettent de charger rapidement un état initial dans la base de données.

## 📁 Fichiers disponibles

| Fichier | Contenu | Nb entrées |
|---------|---------|-----------|
| `users.json` | Rôles + Utilisateurs + Profils patients | 20 |
| `doctors.json` | Spécialités + Profils médecins + Disponibilités | 25 |
| `medications.json` | Médicaments camerounais courants | 20 |
| `facilities.json` | Hôpitaux, cliniques, pharmacies du Cameroun | 34 |

## 🚀 Comment utiliser les fixtures

### Charger toutes les fixtures
```bash
python manage.py loaddata tests/fixtures/users.json
python manage.py loaddata tests/fixtures/doctors.json
python manage.py loaddata tests/fixtures/medications.json
python manage.py loaddata tests/fixtures/facilities.json
```

### Charger une seule fixture
```bash
python manage.py loaddata tests/fixtures/medications.json
```

### Dans les tests Django (TestCase)
```python
class MonTest(TestCase):
    fixtures = [
        "tests/fixtures/users.json",
        "tests/fixtures/doctors.json",
        "tests/fixtures/medications.json",
        "tests/fixtures/facilities.json",
    ]

    def test_quelquechose(self):
        from apps.users.models import User
        self.assertEqual(User.objects.count(), 6)
```

### Dans les tests pytest
```python
@pytest.mark.django_db
def test_avec_fixture(django_db_setup):
    from apps.prescriptions.models import Medication
    # Charger la fixture manuellement
    from django.test.utils import setup_test_environment
    from django.core.management import call_command
    call_command("loaddata", "tests/fixtures/medications.json")
    assert Medication.objects.count() == 20
```

### Vider et recharger les fixtures
```bash
# Réinitialiser la base
python manage.py flush --no-input

# Recharger dans l'ordre (respecter les dépendances)
python manage.py loaddata tests/fixtures/users.json
python manage.py loaddata tests/fixtures/doctors.json
python manage.py loaddata tests/fixtures/medications.json
python manage.py loaddata tests/fixtures/facilities.json
```

## 📋 Données incluses

### users.json
- **Rôles** : patient, doctor, pharmacist, admin
- **Admin** : +237699000001 / admin@camerdoc.cm
- **Patients** : Paul KAMGA (+237699000002), Amina BELLO (+237699000003)
- **Médecins** : Dr. Jean MBOCK (+237699000004), Dr. Alice FOUDA (+237699000005)
- **Pharmacien** : +237699000006

### doctors.json
- **10 spécialités** : Générale, Pédiatrie, Cardiologie, Dermatologie...
- **2 médecins complets** avec disponibilités et langues
- Dr. Jean MBOCK — Médecine générale — Yaoundé — 5000 XAF
- Dr. Alice FOUDA — Infectiologie — Douala — 7000 XAF

### medications.json
- **20 médicaments** courants au Cameroun
- Antipaludéens : Coartem, Artésunate, Quinine
- Antibiotiques : Amoxicilline, Flagyl, Ciprofloxacine, Cotrimoxazole
- Analgésiques : Paracétamol, Ibuprofène
- Et plus : Orasel, Vitamines, Antifongiques, Antidiabétiques...

### facilities.json
- **20 établissements** dans 10 villes du Cameroun
- Yaoundé (7), Douala (5), Bafoussam (2), Limbe (1)...
- Hôpitaux régionaux, cliniques, pharmacies, laboratoires
- Horaires d'ouverture pour certains établissements
