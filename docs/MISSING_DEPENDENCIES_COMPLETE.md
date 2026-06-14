# 📋 AUDIT DÉTAILLÉ — Dépendances manquantes

## ❌ DÉPENDANCES MANQUANTES (2 critiques)

### 1. **matplotlib==3.8.2** ⚠️ CRITIQUE

**Status**: ❌ MANQUANTE  
**Urgence**: 🔴 CRITIQUE

**Où utilisée:**
- Visualisation de l'entraînement des modèles IA
- Génération de graphiques (loss, accuracy, validation)
- TensorBoard callbacks
- Plots de résultats

**Guides qui la mentionnent:**
- `AI_TRAINING_GUIDE.md` (Section 1: Prérequis)
- `AI_MODELS_COMPLETE_GUIDE.md` (Section callbacks)

**À ajouter:**
```
matplotlib==3.8.2
```

---

### 2. **seaborn==0.13.0** ⚠️ CRITIQUE

**Status**: ❌ MANQUANTE  
**Urgence**: 🔴 CRITIQUE

**Où utilisée:**
- Visualisations avancées (heatmaps, confusion matrices)
- Plots statistiques des résultats IA
- Analyse des distributions de prédictions

**Guides qui la mentionnent:**
- `AI_TRAINING_GUIDE.md` (Section 1: Prérequis)

**À ajouter:**
```
seaborn==0.13.0
```

---

## ⚠️ DÉPENDANCES OPTIONNELLES (mais recommandées)

### 3. **jupyter==1.0.0** 📓 OPTIONNEL

**Status**: ❌ MANQUANTE  
**Urgence**: 🟡 RECOMMANDÉ

**Où utilisée:**
- Notebooks interactifs pour exploration
- Entraînement interactif des modèles
- Visualisation en temps réel
- Prototypage et debugging

**À ajouter si:**
- Vous voulez explorer les données
- Vous faites du prototypage
- Vous voulez des notebooks interactifs

**Installation:**
```
jupyter==1.0.0
jupyterlab==4.0.9
```

---

### 4. **pandas==2.1.3** 📊 OPTIONNEL

**Status**: ❌ MANQUANTE  
**Urgence**: 🟡 RECOMMANDÉ

**Où utilisée:**
- Manipulation des données d'entraînement
- Analyse des datasets
- Preprocessing des données IA
- Export/import CSV

**À ajouter si:**
- Vous manipulez des datasets
- Vous faites de l'analyse de données
- Vous travaillez avec des CSV

**Installation:**
```
pandas==2.1.3
```

---

## 🟢 DÉPENDANCES OPTIONNELLES (développement)

Ces packages sont utiles pour le développement local mais **pas nécessaires en production**:

```bash
# Testing
pytest==7.4.3
pytest-django==4.7.0
pytest-cov==4.1.0

# Linting & Format
flake8==6.1.0
black==23.12.0
pylint==3.0.3

# Type checking
mypy==1.7.1
django-stubs==4.2.7

# Development
django-debug-toolbar==4.2.0
```

---

## 📋 RÉSUMÉ DES DÉPENDANCES ACTUELLES

### ✅ Présentes et correctes (35 packages)

```
Framework (5):          Django, DRF, CORS, Filter, SimpleJWT
Database (2):           psycopg2, django-extensions
WebSocket (3):          Channels, Channels-Redis, Daphne
Celery (4):             Celery, Beat, Redis, Django-Redis
IA/ML (6):              TensorFlow, NumPy, Pillow, scikit-learn, pytesseract, OpenCV
Storage (3):            Django-Cloudinary, Cloudinary, WhiteNoise
HTTP (1):               Requests
Phone (2):              PhoneNumber Field, PhoneNumbers
API (1):                DRF Spectacular
Security (2):           python-dotenv, cryptography
Geo (2):                GDAL, Django-Leaflet
Monitoring (1):         Sentry
PDF (2):                ReportLab, WeasyPrint
Firebase (1):           firebase-admin
SMS (1):                Twilio
```

### ❌ Manquantes (2 CRITIQUES)

```
IA/ML Visualization:    matplotlib ← AJOUTER
IA/ML Visualization:    seaborn ← AJOUTER
```

### 🟡 Optionnelles (recommandées)

```
Jupyter:                jupyter, jupyterlab
Data:                   pandas
Dev/Test:               pytest, flake8, black, mypy
```

---

## 🔧 SOLUTION — Modifier requirements.txt

### **Option 1 — Ajouter juste les essentiels**

Ajouter dans la section `# IA / Machine Learning`:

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

### **Option 2 — Ajouter avec optionnels**

```txt
# IA / Machine Learning
tensorflow==2.14.0
numpy==1.24.3
Pillow==10.1.0
scikit-learn==1.3.2
pytesseract==0.3.10
opencv-python-headless==4.8.1.78
matplotlib==3.8.2          # Visualization
seaborn==0.13.0            # Advanced plots
pandas==2.1.3              # Data analysis
jupyter==1.0.0             # Notebooks
```

### **Option 3 — Créer un requirements-dev.txt**

Fichier: `requirements-dev.txt`

```txt
# Include main requirements
-r requirements.txt

# Jupyter & Notebooks
jupyter==1.0.0
jupyterlab==4.0.9

# Data Analysis
pandas==2.1.3

# Testing
pytest==7.4.3
pytest-django==4.7.0
pytest-cov==4.1.0

# Code Quality
flake8==6.1.0
black==23.12.0
pylint==3.0.3

# Type Checking
mypy==1.7.1
django-stubs==4.2.7

# Development Tools
django-debug-toolbar==4.2.0
```

Utilisation:
```bash
pip install -r requirements.txt        # Production
pip install -r requirements-dev.txt    # Development
```

---

## ✅ ACTIONS À FAIRE

### **Immédiatement (critique)**

```bash
# 1. Ajouter à requirements.txt
echo "matplotlib==3.8.2" >> requirements.txt
echo "seaborn==0.13.0" >> requirements.txt

# 2. Installer
pip install -r requirements.txt

# 3. Vérifier
pip list | grep -E "matplotlib|seaborn"
```

### **Fortement recommandé**

```bash
# 1. Ajouter à requirements.txt
echo "pandas==2.1.3" >> requirements.txt
echo "jupyter==1.0.0" >> requirements.txt

# 2. Installer
pip install -r requirements.txt
```

### **Optionnel (développement)**

```bash
# Créer requirements-dev.txt (voir ci-dessus)
# Installer seulement en développement local
pip install -r requirements-dev.txt
```

---

## 📊 TABLEAU COMPARATIF

| Package | Présent | Utilité | Priorité |
|---------|---------|---------|----------|
| matplotlib | ❌ | Visualisation entraînement | 🔴 CRITIQUE |
| seaborn | ❌ | Plots avancés | 🔴 CRITIQUE |
| pandas | ❌ | Data analysis | 🟡 Important |
| jupyter | ❌ | Notebooks interactifs | 🟡 Recommandé |
| pytest | ❌ | Tests unitaires | 🟢 Optionnel |
| flake8 | ❌ | Linting | 🟢 Optionnel |
| mypy | ❌ | Type checking | 🟢 Optionnel |

---

## 🎯 RÉSUMÉ FINAL

**2 dépendances CRITIQUES manquent:**

1. ✅ `matplotlib==3.8.2` — **AJOUTER D'URGENCE**
2. ✅ `seaborn==0.13.0` — **AJOUTER D'URGENCE**

**Après l'ajout:**

```bash
# Copier dans requirements.txt (section IA)
matplotlib==3.8.2
seaborn==0.13.0

# Installer
pip install -r requirements.txt

# Vérifier
python -c "import matplotlib, seaborn; print('✅ OK')"
```

---

**Status**: ⚠️ Incomplet (manquent matplotlib + seaborn)  
**Recommandation**: Ajouter immédiatement  
**Impact**: Modèles IA peuvent être entraînés mais sans visualisation
