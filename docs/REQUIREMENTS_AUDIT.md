# 🔍 Audit des dépendances — CamerDoc Backend

---

## 📊 Résumé

| Catégorie | Status | Détails |
|-----------|--------|---------|
| **Framework** | ✅ OK | Django 4.2.7 + DRF 3.14.0 |
| **Base de données** | ✅ OK | PostgreSQL via psycopg2 |
| **WebSocket** | ✅ OK | Channels 4.0 + Redis |
| **Celery** | ✅ OK | Celery 5.3.4 + Beat |
| **IA/ML** | ⚠️ **INCOMPLET** | TensorFlow OK, **manquent : matplotlib, seaborn** |
| **Stockage** | ✅ OK | Cloudinary + WhiteNoise |
| **API** | ✅ OK | DRF Spectacular 0.26.5 |
| **Sécurité** | ✅ OK | Python-dotenv, cryptography |
| **Notifications** | ✅ OK | Firebase, Twilio |
| **Autres** | ✅ OK | ReportLab, WeasyPrint, GDAL |

---

## ✅ Dépendances présentes et vérifiées

### 🎯 Framework & API

```
Django==4.2.7 ✅
djangorestframework==3.14.0 ✅
django-cors-headers==4.3.1 ✅
django-filter==23.3 ✅
djangorestframework-simplejwt==5.3.0 ✅
drf-spectacular==0.26.5 ✅
```

### 🗄️ Base de données

```
psycopg2-binary==2.9.9 ✅
django-extensions==3.2.3 ✅
```

### 🔌 Temps réel

```
channels==4.0.0 ✅
channels-redis==4.1.0 ✅
daphne==4.0.0 ✅
```

### ⚡ Asynchrone

```
celery==5.3.4 ✅
django-celery-beat==2.5.0 ✅
redis==5.0.1 ✅
django-redis==5.4.0 ✅
```

### 🤖 IA/Machine Learning

```
tensorflow==2.14.0 ✅
numpy==1.24.3 ✅
Pillow==10.1.0 ✅
scikit-learn==1.3.2 ✅
pytesseract==0.3.10 ✅
opencv-python-headless==4.8.1.78 ✅
```

### 📦 Stockage

```
django-cloudinary-storage==0.3.0 ✅
cloudinary==1.36.0 ✅
whitenoise==6.6.0 ✅
```

### 📱 Communication

```
requests==2.31.0 ✅
phonenumbers==8.13.24 ✅
django-phonenumber-field==7.3.0 ✅
firebase-admin==6.2.0 ✅
twilio==8.10.0 ✅
```

### 🗺️ Géolocalisation

```
GDAL==3.7.3 ✅
django-leaflet==0.29.0 ✅
```

### 📄 Documents

```
reportlab==4.0.7 ✅
WeasyPrint==60.2 ✅
```

### 🔒 Sécurité & Monitoring

```
python-dotenv==1.0.0 ✅
cryptography==41.0.5 ✅
sentry-sdk==1.35.0 ✅
```

---

## ⚠️ DÉPENDANCES MANQUANTES pour l'IA

### 1. 📊 Matplotlib

**Status** : ❌ **MANQUANTE**

**Utilisée pour** :
- Visualization de l'entraînement (loss, accuracy)
- Graphiques de validation
- Génération de rapports IA

**À ajouter** :
```
matplotlib==3.8.2
```

**Vérifier dans les guides** :
- Mentionné dans `AI_TRAINING_GUIDE.md` (Section 1 Prérequis)
- Utilisée pour les callbacks TensorBoard

---

### 2. 📈 Seaborn

**Status** : ❌ **MANQUANTE**

**Utilisée pour** :
- Visualisation avancée des matrices de confusion
- Heatmaps des résultats de classification
- Analyse des distributions de predictions

**À ajouter** :
```
seaborn==0.13.0
```

**Vérifier dans les guides** :
- Mentionné dans `AI_TRAINING_GUIDE.md` (Section 1 Prérequis)

---

### 3. 📓 Jupyter/JupyterLab (optionnel)

**Status** : ❌ **OPTIONNEL**

**Utilisée pour** :
- Notebooks d'exploration et prototypage
- Entraînement interactif
- Visualisation en temps réel

**À ajouter si nécessaire** :
```
jupyter==1.0.0
jupyterlab==4.0.9
```

---

## 🔧 Dépendances système requises (pas dans requirements.txt)

### 1. Tesseract-OCR

**Status** : ⚠️ **SYSTÈME**

Bien que `pytesseract` soit dans requirements.txt, la **librairie système Tesseract** doit être installée :

**macOS** :
```bash
conda install -c conda-forge tesseract
# OU
brew install tesseract
```

**Ubuntu/Debian** :
```bash
sudo apt-get install tesseract-ocr
```

**Windows** :
- Télécharger : https://github.com/UB-Mannheim/tesseract/wiki
- Ajouter au PATH

---

### 2. GDAL (système)

**Status** : ⚠️ **SYSTÈME**

Bien que `GDAL==3.7.3` soit dans requirements.txt, les **librairies C** doivent être installées :

**macOS** :
```bash
conda install -c conda-forge gdal
# OU
brew install gdal
```

**Ubuntu/Debian** :
```bash
sudo apt-get install gdal-bin libgdal-dev
```

**Windows** :
- Via OSGeo4W : https://trac.osgeo.org/osgeo4w/
- OU via conda

---

## 📋 Recommandations

### 🟢 Action 1 — Ajouter les dépendances manquantes

Éditer `requirements.txt` et ajouter :

```txt
# Visualisation IA
matplotlib==3.8.2
seaborn==0.13.0
```

**Localisez la section "# IA / Machine Learning" et ajoutez :**

```txt
# IA / Machine Learning
tensorflow==2.14.0
numpy==1.24.3
Pillow==10.1.0
scikit-learn==1.3.2
pytesseract==0.3.10
opencv-python-headless==4.8.1.78
matplotlib==3.8.2          # ← AJOUTER
seaborn==0.13.0            # ← AJOUTER
```

### 🟡 Action 2 — Documenter les dépendances système

Créer un fichier `SYSTEM_DEPENDENCIES.md` :

```markdown
# 🖥️ Dépendances système requises

## Tesseract-OCR (pour l'OCR)

### macOS
\`\`\`bash
brew install tesseract
\`\`\`

### Ubuntu/Debian
\`\`\`bash
sudo apt-get install tesseract-ocr
\`\`\`

### Windows
1. Télécharger: https://github.com/UB-Mannheim/tesseract/wiki
2. Installer avec PATH automatique
```

### 🔵 Action 3 — Dépendances optionnelles pour développement

Créer un fichier `requirements-dev.txt` :

```txt
# Includes main requirements
-r requirements.txt

# Jupyter pour notebooks
jupyter==1.0.0
jupyterlab==4.0.9

# Testing
pytest==7.4.3
pytest-django==4.7.0
pytest-cov==4.1.0

# Linting
flake8==6.1.0
black==23.12.0
pylint==3.0.3

# Type checking
mypy==1.7.1
```

---

## 🚀 Étapes à suivre maintenant

### Étape 1 — Vérifier la version actuelle

```bash
pip list | grep -E "matplotlib|seaborn"
```

**Résultat actuel :**
```
(vide - packages manquants)
```

### Étape 2 — Mettre à jour requirements.txt

```bash
# Ajouter matplotlib et seaborn
echo "matplotlib==3.8.2" >> requirements.txt
echo "seaborn==0.13.0" >> requirements.txt
```

### Étape 3 — Installer dans l'environnement

```bash
# Avec pip
pip install matplotlib==3.8.2 seaborn==0.13.0

# Avec conda
conda install matplotlib==3.8.2 seaborn==0.13.0
```

### Étape 4 — Vérifier

```bash
python -c "
import matplotlib
import seaborn
import tensorflow
import numpy
import scikit-learn
print('✅ Toutes les dépendances IA sont présentes!')
"
```

---

## 📊 Comparaison : requirements.txt vs Guides IA

| Package | requirements.txt | AI_TRAINING_GUIDE | Status |
|---------|------------------|------------------|--------|
| tensorflow | 2.14.0 | 2.14.0 | ✅ OK |
| numpy | 1.24.3 | 1.24.3 | ✅ OK |
| scikit-learn | 1.3.2 | 1.3.2 | ✅ OK |
| Pillow | 10.1.0 | 10.1.0 | ✅ OK |
| opencv-python-headless | 4.8.1.78 | ✅ | ✅ OK |
| pytesseract | 0.3.10 | 0.3.10 | ✅ OK |
| **matplotlib** | ❌ | ✅ | ⚠️ **MANQUANT** |
| **seaborn** | ❌ | ✅ | ⚠️ **MANQUANT** |
| jupyter | ❌ | ✅ (opt) | ⚠️ **MANQUANT** |

---

## ✨ Résumé final

### ✅ Bon état
- Django, DRF, Channels, Celery, Redis
- TensorFlow et numpy avec versions correctes
- OpenCV, Pillow, scikit-learn
- Tout le reste (Firebase, Twilio, etc.)

### ⚠️ À améliorer
- **Ajouter** : `matplotlib==3.8.2` et `seaborn==0.13.0`
- **Documenter** : Dépendances système (Tesseract, GDAL)
- **Créer** : `requirements-dev.txt` pour développement

### 💡 Après ces ajustements
- ✅ Tous les modèles IA pourront s'entraîner correctement
- ✅ Les visualisations fonctionneront
- ✅ Jupyter sera disponible pour l'exploration
- ✅ Les tests de développement seront possibles

---

**Version** : 1.0  
**Date** : 2026-06-05  
**Status** : ✅ Audit complet
