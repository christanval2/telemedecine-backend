# CamerDoc API Documentation

## Base URL
```
http://localhost:8000/api/v1/
```

## Documentation interactive
- **Swagger UI** : http://localhost:8000/api/docs/
- **ReDoc**       : http://localhost:8000/api/redoc/
- **OpenAPI JSON**: http://localhost:8000/api/schema/

---

## Authentification

Tous les endpoints (sauf `/auth/register/`, `/auth/login/`, `/doctors/`, `/facilities/`) nécessitent un token JWT.

```bash
# Header requis
Authorization: Bearer <access_token>
```

### Obtenir un token
```bash
# 1. Inscription
POST /api/v1/auth/register/
{
  "phone":     "+237699000001",
  "password":  "MonMotDePasse123",
  "role_name": "patient"   # patient | doctor | pharmacist
}
# → Retourne user_id, envoie OTP par SMS

# 2. Vérification OTP
POST /api/v1/auth/verify-otp/
{ "user_id": 1, "code": "123456" }
# → Retourne access + refresh tokens

# 3. Connexion directe
POST /api/v1/auth/login/
{ "phone": "+237699000001", "password": "..." }
# → Retourne access + refresh tokens
```

---

## Endpoints principaux

### 🔐 Auth (`/auth/`)
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| POST   | `/register/`              | Créer un compte          |
| POST   | `/verify-otp/`            | Vérifier code OTP        |
| POST   | `/login/`                 | Connexion                |
| POST   | `/logout/`                | Déconnexion              |
| GET    | `/me/`                    | Profil connecté          |
| POST   | `/token/refresh/`         | Rafraîchir le token      |
| POST   | `/change-password/`       | Changer mot de passe     |
| POST   | `/forgot-password/`       | Mot de passe oublié      |

### 👤 Patients (`/patients/`)
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| GET    | `/me/`                    | Mon profil               |
| PUT    | `/me/`                    | Mettre à jour profil     |
| GET    | `/me/allergies/`          | Mes allergies            |
| POST   | `/me/allergies/`          | Ajouter allergie         |
| GET    | `/me/chronic-diseases/`   | Maladies chroniques      |
| GET    | `/me/medical-history/`    | Antécédents médicaux     |

### 👨‍⚕️ Médecins (`/doctors/`)
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| GET    | `/`                       | Liste médecins           |
| GET    | `/<id>/`                  | Détail médecin           |
| GET    | `/specialties/`           | Liste spécialités        |
| GET    | `/me/`                    | Mon profil médecin       |
| PUT    | `/me/`                    | Mettre à jour            |
| POST   | `/me/toggle-availability/`| Basculer disponibilité   |
| GET    | `/me/availabilities/`     | Mes disponibilités       |

### 📅 Consultations (`/consultations/`)
| Method | Endpoint                              | Description           |
|--------|---------------------------------------|-----------------------|
| GET    | `/appointments/`                      | Mes rendez-vous       |
| POST   | `/appointments/create/`               | Prendre RDV           |
| POST   | `/appointments/<id>/cancel/`          | Annuler RDV           |
| POST   | `/appointments/<id>/start/`           | Démarrer consultation |
| GET    | `/<id>/`                              | Détail consultation   |
| POST   | `/<id>/end/`                          | Terminer consultation |
| POST   | `/<id>/messages/`                     | Envoyer message       |
| GET    | `/history/`                           | Historique            |
| POST   | `/reviews/`                           | Laisser un avis       |

### 🤖 IA (`/ai/`)
| Method | Endpoint                  | Description                    |
|--------|---------------------------|--------------------------------|
| POST   | `/symptom-check/`         | Analyser symptômes             |
| POST   | `/malaria-detection/`     | Détecter paludisme (image)     |
| POST   | `/skin-analysis/`         | Analyse dermatologique (image) |
| POST   | `/ocr-prescription/`      | Lire ordonnance (image)        |
| POST   | `/lab-result/`            | Analyser résultat labo (image) |
| GET    | `/history/`               | Historique analyses IA         |

### 💊 Prescriptions (`/prescriptions/`)
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| GET    | `/medications/`           | Liste médicaments        |
| GET    | `/`                       | Mes ordonnances          |
| POST   | `/create/`                | Créer ordonnance (médecin)|
| GET    | `/<id>/`                  | Détail ordonnance        |
| GET    | `/reminders/`             | Rappels médicaments      |
| POST   | `/reminders/`             | Créer rappel             |

### 💳 Paiements (`/payments/`)
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| POST   | `/initiate/`              | Initier paiement         |
| GET    | `/status/<ref>/`          | Vérifier statut          |
| GET    | `/history/`               | Historique transactions  |
| GET    | `/wallet/`                | Mon portefeuille         |
| GET    | `/invoices/`              | Mes factures             |
| POST   | `/webhook/mtn/`           | Webhook MTN MoMo         |

### 🔔 Notifications (`/notifications/`)
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| GET    | `/`                       | Mes notifications        |
| GET    | `/unread-count/`          | Nombre non lues          |
| POST   | `/mark-all-read/`         | Tout marquer comme lu    |
| POST   | `/push-token/`            | Enregistrer token push   |
| GET    | `/epidemic-alerts/`       | Alertes épidémiques      |

### 💬 Messages (`/messages/`)
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| GET    | `/`                       | Mes conversations        |
| POST   | `/start/`                 | Démarrer conversation    |
| GET    | `/<id>/messages/`         | Messages d'une conv.     |
| POST   | `/<id>/send/`             | Envoyer message          |

### 🏥 Établissements (`/facilities/`)
| Method | Endpoint                  | Description              |
|--------|---------------------------|--------------------------|
| GET    | `/`                       | Liste établissements     |
| GET    | `/nearby/`                | Établissements proches   |
| GET    | `/<id>/`                  | Détail établissement     |

### ⚙️ Administration (`/admin/`)
| Method | Endpoint                           | Description              |
|--------|------------------------------------|--------------------------|
| GET    | `/dashboard/`                      | Statistiques globales    |
| GET    | `/users/`                          | Liste utilisateurs       |
| POST   | `/users/<id>/toggle-block/`        | Bloquer/débloquer        |
| POST   | `/doctors/<id>/verify/`            | Vérifier médecin         |
| GET    | `/stats/consultations/`            | Stats consultations      |
| GET    | `/stats/revenue/`                  | Stats revenus            |
| POST   | `/epidemic-alerts/create/`         | Créer alerte épidémique  |

---

## Codes d'erreur

| Code | Description                                |
|------|--------------------------------------------|
| 400  | Données invalides                          |
| 401  | Non authentifié (token manquant/expiré)    |
| 403  | Accès refusé (rôle insuffisant)            |
| 404  | Ressource introuvable                      |
| 422  | Erreur de validation                       |
| 503  | Service IA temporairement indisponible     |

## Format des erreurs
```json
{
  "success": false,
  "status_code": 400,
  "message": "Description de l'erreur",
  "errors": {
    "field_name": ["Message d'erreur détaillé"]
  }
}
```

## WebSocket

### Chat privé
```
ws://localhost:8000/ws/chat/<conv_id>/?token=<access_token>
```

### Consultation en temps réel
```
ws://localhost:8000/ws/consultation/<consultation_id>/?token=<access_token>
```

### Messages entrants
```json
{ "type": "message", "content": "Texte du message" }
{ "type": "typing",  "is_typing": true }
```

### Messages sortants
```json
{ "type": "message", "id": 1, "content": "...", "sender_id": 5, "sent_at": "..." }
{ "type": "typing",  "user_id": 5, "is_typing": true }
```
