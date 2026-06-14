# 🏥 CamerDoc — Backend Django

Plateforme de télémédecine intelligente pour le Cameroun.

## 🚀 Stack

| Composant       | Technologie                    |
|----------------|-------------------------------|
| Framework       | Django 4.2 + DRF               |
| Base de données | PostgreSQL 15 + PostGIS        |
| Cache           | Redis 7                        |
| Tâches async    | Celery + django-celery-beat    |
| WebSocket       | Django Channels + Redis        |
| IA              | TensorFlow 2.14 + Tesseract    |
| Stockage        | Cloudinary                     |
| Notifications   | Firebase FCM                   |
| SMS             | Twilio / Orange SMS API        |
| Paiements       | MTN MoMo + Orange Money        |
| Documentation   | drf-spectacular (Swagger)      |
| Déploiement     | Docker Compose                 |

## 📦 Installation

```bash
# 1. Cloner
git clone https://github.com/ton-repo/cameradoc-backend
cd cameradoc-backend

# 2. Environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 3. Dépendances
pip install -r requirements.txt

# 4. Variables d'environnement
cp .env.example .env
# Éditer .env avec vos valeurs

# 5. Base de données
python manage.py makemigrations
python manage.py migrate

# 6. Données initiales
python scripts/seed_db.py
python scripts/seed_medications.py
python scripts/seed_facilities.py

# 7. Lancer le serveur
python manage.py runserver
# ou avec WebSocket support :
daphne -b 0.0.0.0 -p 8000 cameradoc.asgi:application
```

## 🐳 Docker

```bash
# Démarrer tous les services
docker-compose up -d

# Voir les logs
docker-compose logs -f web

# Exécuter les migrations
docker-compose exec web python manage.py migrate

# Seed
docker-compose exec web python scripts/seed_db.py
```

## 🧪 Tests

```bash
# Lancer tous les tests
pytest tests/ -v

# Avec coverage
pytest tests/ --cov=apps --cov-report=html

# App spécifique
pytest apps/users/tests.py -v
```

## 🤖 Modèles IA

```bash
# Entraîner tous les modèles
python scripts/train_models.py

# Modèle spécifique
python scripts/train_models.py --model symptom
python scripts/train_models.py --model malaria
```

## 📚 Documentation API

```
Swagger : http://localhost:8000/api/docs/
ReDoc   : http://localhost:8000/api/redoc/
```

## 🏗️ Architecture

```
cameradoc_backend/
├── apps/                  # 14 applications Django
│   ├── users/             # Auth JWT + OTP
│   ├── patients/          # Profils patients
│   ├── doctors/           # Profils médecins
│   ├── pharmacists/       # Profils pharmaciens
│   ├── consultations/     # RDV + WebSocket
│   ├── prescriptions/     # Ordonnances + rappels
│   ├── ai_engine/         # Service IA central
│   ├── medical_records/   # Dossier médical
│   ├── pharmacies/        # Stocks + commandes
│   ├── payments/          # MTN MoMo + Orange Money
│   ├── notifications/     # Firebase FCM + SMS
│   ├── messaging/         # Chat WebSocket
│   ├── facilities/        # Carte santé GPS
│   └── administration/    # Dashboard admin
├── ai_models/             # Modèles TensorFlow
│   ├── symptom_classifier/# BiLSTM (20 maladies)
│   ├── malaria_detector/  # MobileNetV2
│   ├── skin_analyzer/     # EfficientNetB0
│   ├── ocr_engine/        # Tesseract + NLP
│   └── lab_analyzer/      # Vision + règles
├── core/                  # Utilitaires partagés
├── scripts/               # Seeds + entraînement
├── tests/                 # Tests unitaires + intégration
└── docs/                  # Documentation API
```

## 👥 Rôles utilisateurs

| Rôle        | Accès                                        |
|-------------|----------------------------------------------|
| patient     | Consultations, IA, ordonnances, pharmacies   |
| doctor      | Gestion consultations, prescriptions         |
| pharmacist  | Stocks, commandes                            |
| admin       | Dashboard, modération, statistiques          |

## 📱 Variables d'environnement

Voir `.env.example` pour la liste complète.

---
*CamerDoc — Institut Africain d'Informatique (IAI Cameroun)*
