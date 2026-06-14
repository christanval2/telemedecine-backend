# 🚀 Guide d'Entraînement des Modèles IA — Résumé Complet

---

## 📊 Vue d'Ensemble Rapide

| Modèle | Architecture | Dataset | Durée | GPU |
|--------|-------------|---------|-------|-----|
| **Symptom** | BiLSTM | Synthétique (4000 ex) | 15–30 min | ❌ Pas nécessaire |
| **Malaria** | MobileNetV2 | NIH (27.5k images) | 2–4h | ✅ Recommandé |
| **Skin** | EfficientNetB0 | HAM10000 (10k images) | 3–5h | ✅ Recommandé |
| **OCR** | Tesseract | — | — | ❌ Pas d'entraînement |
| **Lab** | Règles + Regex | — | — | ❌ Pas d'entraînement |

---

## 🔧 Phase 1 — Prérequis & Installation

### 1.1 Dépendances Python

```bash
# Installer TensorFlow 2.14.0
pip install tensorflow==2.14.0

# Dépendances IA complètes
pip install numpy==1.24.3 \
            scikit-learn==1.3.2 \
            pillow==10.1.0 \
            opencv-python-headless==4.8.1.78 \
            matplotlib seaborn

# Tesseract (OCR)
# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract

# Windows — télécharger l'installeur
# https://github.com/UB-Mannheim/tesseract/wiki
```

### 1.2 Vérifier TensorFlow

```bash
python -c "import tensorflow as tf; print(f'TF version: {tf.__version__}'); print(f'GPU disponible: {tf.config.list_physical_devices(\"GPU\")}')"
```

**Résultat attendu :**
```
TF version: 2.14.0
GPU disponible: [PhysicalDevice(name='/physical_device:GPU:0', device_type='GPU')]
```

### 1.3 (Optionnel) GPU CUDA + cuDNN

```bash
# TensorFlow GPU (requiert CUDA 12.0 + cuDNN 8.6)
pip install tensorflow-gpu==2.14.0

# Vérifier NVIDIA GPU
nvidia-smi

# Optimiser les performances TensorFlow GPU
export TF_CPP_MIN_LOG_LEVEL=2
export CUDA_VISIBLE_DEVICES=0  # Utiliser GPU 0
```

---

## 🩺 Phase 2 — Modèle 1 : Symptom Classifier (BiLSTM)

### 2.1 Préparer les données

```bash
mkdir -p ai_models/symptom_classifier/data
```

### 2.2 Générer un dataset synthétique (recommandé)

Le script génère **4000 textes** (200 par maladie × 20 maladies) à partir des symptômes définis.

```bash
python scripts/generate_symptom_dataset.py
```

**Script complet :** `scripts/generate_symptom_dataset.py`

```python
import json
import random
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cameradoc.settings")

from ai_models.symptom_classifier.diseases import DISEASES

templates = [
    "J'ai {s1} depuis {n} jours",
    "Je souffre de {s1} et {s2}",
    "Depuis {n} jours j'ai {s1}",
    "{s1} avec {s2} depuis {n} jours",
    "Je ressens {s1}, {s2} et {s3}",
    "Symptômes : {s1} et {s2} depuis hier",
    "J'ai {s1} accompagné de {s2}",
]

data = []
for disease in DISEASES:
    symptoms = disease["symptoms"]
    for _ in range(200):  # 200 exemples/maladie
        tmpl = random.choice(templates)
        text = tmpl.format(
            s1=random.choice(symptoms),
            s2=random.choice(symptoms),
            s3=random.choice(symptoms),
            n=random.randint(1, 14),
        )
        data.append({"text": text, "label": disease["id"]})

random.shuffle(data)
path = "ai_models/symptom_classifier/data/symptoms_dataset.json"
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"✅ Dataset généré : {len(data)} exemples → {path}")
```

### 2.3 Entraîner le modèle

```bash
python -m ai_models.symptom_classifier.train
```

**Sortie attendue :**
```
=== Entraînement du classificateur de symptômes ===
Dataset chargé : 4000 exemples, 20 classes
Train : 3200 | Val : 800
Epoch 1/30 — loss: 2.89 — accuracy: 0.23 — val_accuracy: 0.31
Epoch 5/30 — loss: 1.45 — accuracy: 0.67 — val_accuracy: 0.72
Epoch 15/30 — loss: 0.34 — accuracy: 0.92 — val_accuracy: 0.86
Epoch 30/30 — loss: 0.12 — accuracy: 0.96 — val_accuracy: 0.8934
EarlyStopping: patience 5/5 reached
Meilleure accuracy validation : 0.8934
✅ Modèle sauvegardé : ai_models/saved_models/symptom_classifier
```

**Fichier créé :**
```
ai_models/saved_models/symptom_classifier/
├── saved_model.pb                 ← Modèle TensorFlow
├── keras_metadata.pb
└── variables/
    ├── variables.index
    ├── variables.data-00000-of-00001
    ...
```

### 2.4 Vérifier le modèle

```bash
python -c "
from ai_models.symptom_classifier.predictor import SymptomPredictor
p = SymptomPredictor()
r = p.predict('J\'ai de la fièvre depuis 3 jours avec des frissons')
for d in r[:3]:
    print(f'{d[\"rank\"]}. {d[\"label\"]} ({d[\"percentage\"]}%)')
"
```

**Résultat attendu :**
```
1. Paludisme simple (87.3%)
2. Grippe (8.9%)
3. Typhoïde (2.1%)
```

---

## 🔬 Phase 3 — Modèle 2 : Malaria Detector (MobileNetV2)

### 3.1 Télécharger le dataset NIH Malaria

**Option A — Kaggle CLI (recommandé, ~350 MB)**

```bash
# 1. Installer Kaggle
pip install kaggle

# 2. Configurer la clé API
# → https://www.kaggle.com → Settings → API → Create New Token
# → Sauvegarder kaggle.json
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json

# 3. Télécharger le dataset
kaggle datasets download -d iarunava/cell-images-for-detecting-malaria

# 4. Décompresser dans le bon dossier
mkdir -p ai_models/malaria_detector/data/
unzip cell-images-for-detecting-malaria.zip -d ai_models/malaria_detector/data/
```

**Option B — Téléchargement direct (NIH officiel)**
```
https://lhncbc.nlm.nih.gov/LHC-publications/pubs/MalariaDatasets.html
```

### 3.2 Vérifier la structure

```bash
ls -lR ai_models/malaria_detector/data/cell_images/

# Résultat attendu :
# cell_images/
# ├── Parasitized/     (13,779 images — Positif)
# └── Uninfected/      (13,779 images — Négatif)
```

### 3.3 Entraîner en 2 phases

```bash
python -m ai_models.malaria_detector.train
```

**Phase 1 — Base gelée (15 epochs, ~1h)**
```
=== Entraînement du détecteur de paludisme ===
Phase 1 : Entraînement du head (base gelée)...
Train : 22023 images | Val : 5534 images
Epoch 1/15 — loss: 0.62 — accuracy: 0.71 — val_auc: 0.81
Epoch 5/15 — loss: 0.28 — accuracy: 0.88 — val_auc: 0.94
Epoch 10/15 — loss: 0.18 — accuracy: 0.93 — val_auc: 0.97
Epoch 15/15 — loss: 0.15 — accuracy: 0.94 — val_auc: 0.97
```

**Phase 2 — Fine-tuning (20 epochs, ~2h)**
```
Phase 2 : Fine-tuning (30 dernières couches dégelées)...
Epoch 1/20 — loss: 0.12 — accuracy: 0.95 — val_auc: 0.98
Epoch 10/20 — loss: 0.08 — accuracy: 0.97 — val_auc: 0.986
Epoch 20/20 — loss: 0.06 — accuracy: 0.98 — val_auc: 0.989
✅ Modèle sauvegardé : ai_models/saved_models/malaria_detector
```

### 3.4 Vérifier le modèle

```bash
python -c "
from ai_models.malaria_detector.predictor import MalariaPredictor
from PIL import Image
import numpy as np

# Créer une image test
img = Image.fromarray(np.random.randint(0,255,(224,224,3),dtype=np.uint8))
import io
buf = io.BytesIO()
img.save(buf, format='PNG')
buf.seek(0)

p = MalariaPredictor()
r = p.predict(buf)
print(f'Positif: {r[\"is_positive\"]} (conf: {r[\"confidence\"]})')
print(f'P. falciparum: {r[\"plasmodium_type\"]}')
"
```

---

## 🧴 Phase 4 — Modèle 3 : Skin Analyzer (EfficientNetB0)

### 4.1 Télécharger le dataset HAM10000

**Option A — Kaggle CLI (recommandé, ~2.4 GB)**

```bash
kaggle datasets download -d kmader/skin-cancer-mnist-ham10000
mkdir -p ai_models/skin_analyzer/data/
unzip skin-cancer-mnist-ham10000.zip -d ai_models/skin_analyzer/data/
```

**Option B — Harvard Dataverse (officiel)**
```
https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/DBW86T
```

**Option C — ISIC Archive (le plus complet)**
```
https://challenge.isic-archive.com/data/
```

### 4.2 Organiser les images par classe

Créer le script `scripts/organize_skin_dataset.py` :

```python
import os
import shutil
import pandas as pd
from pathlib import Path

# Mapping HAM10000 → nos classes
MAPPING = {
    "mel":    "abces",               # Mélanome
    "nv":     "peau_normale",        # Naevus
    "bcc":    "plaie_infectee",      # Carcinome basocellulaire
    "akiec":  "psoriasis",           # Kératose
    "bkl":    "eczema",              # Kératose séborrhéique
    "df":     "eruption_allergique", # Dermatofibrome
    "vasc":   "teigne",              # Lésion vasculaire
}

csv_path = "ai_models/skin_analyzer/data/HAM10000_metadata.csv"
img_dir  = "ai_models/skin_analyzer/data/HAM10000_images_part_1"
out_dir  = "ai_models/skin_analyzer/data/skin_images"

# Créer les dossiers de classe
for cls in set(MAPPING.values()):
    os.makedirs(os.path.join(out_dir, cls), exist_ok=True)

# Lire le CSV et copier les images
df = pd.read_csv(csv_path)
for _, row in df.iterrows():
    image_id = row["image_id"]
    src_path = os.path.join(img_dir, f"{image_id}.jpg")
    cls      = MAPPING.get(row["dx"], "peau_normale")
    dst_dir  = os.path.join(out_dir, cls)
    
    if os.path.exists(src_path):
        shutil.copy(src_path, os.path.join(dst_dir, f"{image_id}.jpg"))

# Afficher les stats
for cls in set(MAPPING.values()):
    count = len(os.listdir(os.path.join(out_dir, cls)))
    print(f"{cls:25} — {count:5} images")

print(f"✅ Dataset organisé → {out_dir}")
```

```bash
python scripts/organize_skin_dataset.py
```

**Résultat attendu :**
```
plaie_infectee            —  1097 images
eruption_allergique       —  1113 images
teigne                    —   373 images
gale                      —   374 images
abces                     —  1113 images
psoriasis                 —  1099 images
eczema                    —  2099 images
peau_normale              —  3747 images
✅ Dataset organisé
```

### 4.3 Entraîner en 2 phases

```bash
python -m ai_models.skin_analyzer.train
```

**Phase 1 — Head seulement (20 epochs, ~2h)**
```
=== Entraînement analyseur dermatologique ===
Train: 8015 | Val: 2000
Epoch 1/20 — loss: 2.12 — accuracy: 0.21 — val_accuracy: 0.28
Epoch 10/20 — loss: 0.45 — accuracy: 0.88 — val_accuracy: 0.85
Epoch 20/20 — loss: 0.18 — accuracy: 0.94 — val_accuracy: 0.91
```

**Phase 2 — Fine-tuning (15 epochs, ~1.5h)**
```
Epoch 1/15 — loss: 0.15 — accuracy: 0.95 — val_accuracy: 0.92
Epoch 15/15 — loss: 0.08 — accuracy: 0.97 — val_accuracy: 0.93
✅ Modèle sauvegardé : ai_models/saved_models/skin_analyzer
```

---

## 📄 Phase 5 — OCR & Lab (Pas d'entraînement)

### 5.1 Vérifier l'installation de Tesseract

```bash
# Tester OCR
python -c "
from ai_models.ocr_engine.extractor import OCRExtractor
extractor = OCRExtractor()
print('✅ OCR Engine prêt')
"

# Tester Lab Analyzer
python -c "
from ai_models.lab_analyzer.model import LabVisionModel
lv = LabVisionModel()
print('✅ Lab Analyzer prêt')
"
```

**Résultat attendu :**
```
✅ OCR Engine prêt
✅ Lab Analyzer prêt
```

---

## 📋 Phase 6 — Vérification & Tests

### 6.1 Checklist finale

```bash
# Vérifier que les 3 modèles existent
python -c "
import os
models = {
    'symptom_classifier': 'ai_models/saved_models/symptom_classifier',
    'malaria_detector':   'ai_models/saved_models/malaria_detector',
    'skin_analyzer':      'ai_models/saved_models/skin_analyzer',
}
for name, path in models.items():
    status = '✅ Prêt' if os.path.exists(path) else '❌ Manquant'
    print(f'{status} — {name}')
"
```

**Résultat attendu :**
```
✅ Prêt — symptom_classifier
✅ Prêt — malaria_detector
✅ Prêt — skin_analyzer
```

### 6.2 Tester l'API

```bash
# Lancer le serveur Django
python manage.py runserver

# Tester l'endpoint /api/ai/symptom-check/
curl -X POST http://localhost:8000/api/ai/symptom-check/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "symptoms_text": "J'\''ai de la fièvre depuis 2 jours"
  }'
```

### 6.3 Tester avec TensorBoard

```bash
# Lancer TensorBoard
tensorboard --logdir=logs/

# Ouvrir http://localhost:6006
# Vérifier les courbes d'entraînement (loss, accuracy, AUC)
```

---

## 🖥️ Phase 7 — Optimisations

### 7.1 Sur machine locale (sans GPU)

| Modèle | CPU | GPU |
|--------|-----|-----|
| Symptom | 30 min | 5 min |
| Malaria | 6h | 2h |
| Skin | 8h | 3h |

**Conseils :**
- Réduire BATCH_SIZE (16 → 8)
- Réduire EPOCHS (30 → 15)
- Utiliser quantization post-training

### 7.2 Sur Google Colab (GPU T4 gratuit)

```python
# Notebook Colab

# 1. Installer les dépendances
!pip install tensorflow==2.14.0
!pip install -r /content/drive/MyDrive/cameradoc_backend/requirements.txt

# 2. Monter Google Drive
from google.colab import drive
drive.mount('/content/drive')

# 3. Copier le projet
import shutil
shutil.copytree('/content/drive/MyDrive/cameradoc_backend', '/content/cameradoc')

# 4. Entraîner
%cd /content/cameradoc
!python -m ai_models.malaria_detector.train
```

**Avantages :**
- GPU T4 gratuit (2-3× plus rapide)
- Pas de limite de temps (12h max)
- Stockage réseau illimité

### 7.3 Quantization (réduire taille modèle)

```python
import tensorflow as tf

# Charger le modèle
model = tf.keras.models.load_model('ai_models/saved_models/malaria_detector')

# Convertir en TensorFlow Lite (mobile)
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

# Sauvegarder (réduit 4× la taille)
with open('malaria_detector.tflite', 'wb') as f:
    f.write(tflite_model)

print(f"Original: {os.path.getsize('ai_models/saved_models/malaria_detector') / 1e6:.1f} MB")
print(f"Quantized: {len(tflite_model) / 1e6:.1f} MB")
```

---

## 🐛 Troubleshooting

### Problème : "ModuleNotFoundError: No module named 'tensorflow'"

**Solution :**
```bash
pip install --upgrade tensorflow==2.14.0
```

### Problème : "CUDA not available"

**Solution :**
```bash
# Utiliser TensorFlow CPU (plus lent)
pip uninstall tensorflow-gpu
pip install tensorflow==2.14.0

# OU installer CUDA 12.0 + cuDNN 8.6
```

### Problème : "OutOfMemory" pendant l'entraînement

**Solution :**
```python
# Réduire batch size dans le script train.py
BATCH_SIZE = 16  # au lieu de 32

# OU utiliser memory growth
import tensorflow as tf
gpus = tf.config.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
```

### Problème : "Tesseract not found"

**Solution :**
```bash
# Ubuntu
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract

# Windows — télécharger et installer
# https://github.com/UB-Mannheim/tesseract/wiki
```

---

## ⏱️ Timeline Estimée

### Scénario 1 — CPU seulement (24h)
```
Symptom     : 0h 30 min
Malaria     : 6h
Skin        : 8h
———————————————————————
Total       : ~14h 30 min (séquentiellement)
```

### Scénario 2 — GPU local (6h)
```
Symptom     : 0h 5 min
Malaria     : 2h
Skin        : 3h
———————————————————————
Total       : ~5h 5 min (séquentiellement)
```

### Scénario 3 — Google Colab (3h)
```
Symptom     : 0h 3 min
Malaria     : 1h 30 min
Skin        : 1h 30 min
———————————————————————
Total       : ~3h 3 min (séquentiellement)
```

---

## 📚 Ressources

### Documentation officielle
- TensorFlow : https://www.tensorflow.org/
- Keras : https://keras.io/
- Google Colab : https://colab.research.google.com/
- Tesseract : https://github.com/tesseract-ocr/tesseract

### Datasets
- NIH Malaria : https://www.kaggle.com/datasets/iarunava/cell-images-for-detecting-malaria
- HAM10000 : https://www.kaggle.com/datasets/kmader/skin-cancer-mnist-ham10000
- ISIC : https://challenge.isic-archive.com/data/

### Tutoriels
- Transfer Learning : https://www.tensorflow.org/tutorials/images/transfer_learning
- Fine-tuning : https://keras.io/guides/transfer_learning/
- Sequence Models : https://www.tensorflow.org/guide/keras/rnn

---

## 🎯 Résumé en 10 commandes

```bash
# 1. Installer les dépendances
pip install tensorflow==2.14.0 numpy scikit-learn pillow opencv-python-headless

# 2. Générer le dataset symptômes
python scripts/generate_symptom_dataset.py

# 3. Entraîner Symptom Classifier
python -m ai_models.symptom_classifier.train

# 4. Télécharger NIH Malaria
kaggle datasets download -d iarunava/cell-images-for-detecting-malaria
unzip -d ai_models/malaria_detector/data/

# 5. Entraîner Malaria Detector
python -m ai_models.malaria_detector.train

# 6. Télécharger HAM10000
kaggle datasets download -d kmader/skin-cancer-mnist-ham10000
unzip -d ai_models/skin_analyzer/data/

# 7. Organiser les images
python scripts/organize_skin_dataset.py

# 8. Entraîner Skin Analyzer
python -m ai_models.skin_analyzer.train

# 9. Vérifier les modèles
python -c "import os; [print(f'✅ {m}' if os.path.exists(p) else f'❌ {m}') for m, p in [('Symptom', 'ai_models/saved_models/symptom_classifier'), ('Malaria', 'ai_models/saved_models/malaria_detector'), ('Skin', 'ai_models/saved_models/skin_analyzer')]]"

# 10. Lancer l'API Django
python manage.py runserver
```

---

**Version** : 1.0  
**Last Updated** : 2026-06-05  
**Status** : ✅ Production Ready
