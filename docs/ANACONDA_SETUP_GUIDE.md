# 🐍 Guide Complet — Anaconda pour CamerDoc IA

---

## 📋 Sommaire

1. [Vérifier l'installation](#vérifier-linstallation)
2. [Créer un environnement](#créer-un-environnement)
3. [Installer les dépendances](#installer-les-dépendances)
4. [GPU avec Anaconda](#gpu-avec-anaconda)
5. [Entraîner les modèles](#entraîner-les-modèles)
6. [Commandes utiles](#commandes-utiles)
7. [Jupyiter Notebook](#jupyter-notebook)

---

## ✅ Vérifier l'installation

### Vérifier que Anaconda est installé

```bash
conda --version
```

**Résultat attendu :**
```
conda 24.1.2  (ou une version similaire)
```

### Vérifier la liste des environnements existants

```bash
conda env list
```

**Résultat attendu :**
```
# conda environments:
#
base                  *  /Users/username/anaconda3
```

---

## 🏗️ Créer un environnement

### Étape 1 — Créer l'environnement pour CamerDoc

Créer un environnement Python **3.10** (compatible TensorFlow 2.14)

```bash
conda create -n cameradoc python=3.10
```

**Résultat :**
```
Collecting package metadata (current_repodata.json): done
Solving environment: done
==> WARNING: A newer version of conda exists. <==
...
Proceed ([y]/n)? y

Preparing transaction: done
Verifying transaction: done
Executing transaction: done
...
environment location: /Users/username/anaconda3/envs/cameradoc

To activate this environment, use

     conda activate cameradoc
```

### Étape 2 — Activer l'environnement

```bash
conda activate cameradoc
```

**Vous verrez le prompt changer :**
```
(cameradoc) ~ $
```

✅ **Vous êtes maintenant dans l'environnement `cameradoc`!**

---

## 📦 Installer les dépendances

### Option A — Installation manuelle (recommandé)

#### 1. TensorFlow

```bash
# CPU (recommandé pour commencer)
conda install tensorflow==2.14.0

# OU GPU (si vous avez une NVIDIA GPU)
conda install tensorflow::tensorflow-gpu==2.14.0
```

#### 2. NumPy et ScikitLearn

```bash
conda install numpy::numpy==1.24.3 scikit-learn::scikit-learn==1.3.2
```

#### 3. Images (Pillow) et Vision

```bash
conda install pillow::pillow==10.1.0 opencv::opencv-python-headless==4.8.1.78
```

#### 4. Utilitaires

```bash
conda install matplotlib seaborn pandas jupyter
```

#### 5. Tesseract (OCR)

```bash
# macOS
conda install -c conda-forge tesseract

# Ubuntu/Debian — installer via apt (pas via conda)
sudo apt-get install tesseract-ocr

# Windows — télécharger l'installeur
# https://github.com/UB-Mannheim/tesseract/wiki
```

#### 6. Django et DRF

```bash
conda install django==4.2.7 djangorestframework==3.14.0
```

### Option B — Installation depuis requirements.txt

```bash
# Depuis le dossier du projet
cd cameradoc_backend

# Installer toutes les dépendances
conda install --file requirements.txt
```

---

## 🎯 GPU avec Anaconda

### Étape 1 — Vérifier le GPU

```bash
python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"
```

**Si GPU détecté :**
```
[PhysicalDevice(name='/physical_device:GPU:0', device_type='GPU')]
```

**Si pas de GPU :**
```
[]
```

### Étape 2 — Installer CUDA + cuDNN via Conda (recommandé)

```bash
# Installer CUDA 12.0 et cuDNN 8.6
conda install cuda-toolkit::cuda-toolkit=12.0 cudnn::cudnn=8.6

# Vérifier
nvidia-smi
```

### Étape 3 — Installer TensorFlow GPU

```bash
conda install tensorflow::tensorflow-gpu==2.14.0
```

### Étape 4 — Tester le GPU

```bash
python -c "
import tensorflow as tf
print(f'GPU Devices: {len(tf.config.list_physical_devices(\"GPU\"))}')
print(f'GPU Memory Growth: ')
gpus = tf.config.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
    print(f'  - {gpu}')
"
```

---

## 🚀 Entraîner les modèles

### Activation de l'environnement

**À chaque session, activez d'abord l'environnement :**

```bash
conda activate cameradoc
```

### Modèle 1 — Symptom Classifier (5 min)

```bash
# Générer le dataset
python scripts/generate_symptom_dataset.py

# Entraîner
python -m ai_models.symptom_classifier.train
```

### Modèle 2 — Malaria Detector (2-4h)

```bash
# Télécharger le dataset (première fois)
pip install kaggle
kaggle datasets download -d iarunava/cell-images-for-detecting-malaria
unzip cell-images-for-detecting-malaria.zip -d ai_models/malaria_detector/data/

# Entraîner
python -m ai_models.malaria_detector.train
```

### Modèle 3 — Skin Analyzer (3-5h)

```bash
# Télécharger
kaggle datasets download -d kmader/skin-cancer-mnist-ham10000
unzip skin-cancer-mnist-ham10000.zip -d ai_models/skin_analyzer/data/

# Organiser les images
python scripts/organize_skin_dataset.py

# Entraîner
python -m ai_models.skin_analyzer.train
```

---

## 🛠️ Commandes utiles

### Gestion des environnements

```bash
# Lister les environnements
conda env list

# Activer un environnement
conda activate cameradoc

# Désactiver (revenir à base)
conda deactivate

# Supprimer un environnement
conda env remove --name cameradoc

# Dupliquer un environnement
conda create --name cameradoc_backup --clone cameradoc
```

### Gestion des packages

```bash
# Lister les packages installés
conda list

# Installer un package
conda install numpy==1.24.3

# Mettre à jour un package
conda update numpy

# Désinstaller un package
conda uninstall numpy

# Chercher un package
conda search tensorflow
```

### Exporter/Importer un environnement

```bash
# Exporter (sauvegarder l'environnement)
conda env export -n cameradoc > environment.yml

# Importer (recréer l'environnement depuis un backup)
conda env create -f environment.yml
```

### Nettoyer les caches

```bash
# Supprimer les packages inutilisés
conda clean --all

# Afficher l'espace disque utilisé
conda clean --dry-run --all
```

---

## 📓 Jupyter Notebook

### Installer Jupyter dans l'environnement

```bash
conda install jupyter notebook

# OU JupyterLab (plus moderne)
conda install jupyterlab
```

### Lancer Jupyter

```bash
jupyter notebook

# OU JupyterLab
jupyter lab
```

**Résultat :**
```
To access the notebook, open this file in a browser:
    file:///Users/username/.local/share/jupyter/runtime/nbserver_xyz.json
Or copy and paste one of these URLs:
    http://localhost:8888/?token=abcd1234...
```

### Créer un notebook pour entraîner les modèles

**Fichier :** `notebooks/train_models.ipynb`

```python
# Cell 1 — Imports
import os
import sys
os.environ['CUDA_VISIBLE_DEVICES'] = '0'

from ai_models.symptom_classifier.train import train as train_symptom
from ai_models.malaria_detector.train import train as train_malaria
from ai_models.skin_analyzer.train import train as train_skin

# Cell 2 — Entraîner Symptom Classifier
print("=" * 50)
print("Entraînement Symptom Classifier...")
print("=" * 50)
train_symptom()

# Cell 3 — Entraîner Malaria Detector
print("=" * 50)
print("Entraînement Malaria Detector...")
print("=" * 50)
train_malaria()

# Cell 4 — Entraîner Skin Analyzer
print("=" * 50)
print("Entraînement Skin Analyzer...")
print("=" * 50)
train_skin()
```

### Monitorer avec TensorBoard dans Jupyter

```python
# Charger l'extension TensorBoard
%load_ext tensorboard

# Afficher les logs d'entraînement
%tensorboard --logdir=logs/
```

---

## 🔄 Workflow complet

### 1️⃣ Première configuration (une seule fois)

```bash
# 1. Créer l'environnement
conda create -n cameradoc python=3.10

# 2. Activer
conda activate cameradoc

# 3. Installer les dépendances
conda install tensorflow==2.14.0 \
              numpy::numpy==1.24.3 \
              scikit-learn::scikit-learn==1.3.2 \
              pillow::pillow==10.1.0 \
              opencv::opencv-python-headless==4.8.1.78 \
              matplotlib seaborn pandas

# 4. Django (optionnel)
conda install django==4.2.7 djangorestframework==3.14.0

# 5. Exporter pour plus tard
conda env export -n cameradoc > environment.yml
```

### 2️⃣ Sessions futures

```bash
# 1. Activer l'environnement
conda activate cameradoc

# 2. Se placer dans le dossier du projet
cd cameradoc_backend

# 3. Entraîner les modèles
python -m ai_models.symptom_classifier.train

# 4. Déactiver quand c'est fini
conda deactivate
```

### 3️⃣ Sur un nouvel ordinateur

```bash
# 1. Importer l'environnement
conda env create -f environment.yml

# 2. Activer
conda activate cameradoc

# 3. C'est prêt!
```

---

## ⚡ Optimisations Anaconda

### 1. Utiliser Mamba (plus rapide)

Mamba est une alternative plus rapide à Conda.

```bash
# Installer Mamba
conda install -c conda-forge mamba

# Utiliser mamba à la place de conda
mamba create -n cameradoc python=3.10
mamba install tensorflow==2.14.0
```

### 2. Créer un script de configuration

**Fichier :** `setup_anaconda.sh`

```bash
#!/bin/bash

# Créer l'environnement
conda create -n cameradoc python=3.10 -y

# Activer
source activate cameradoc

# Installer TensorFlow
conda install tensorflow==2.14.0 -y

# Installer numpy, scikit-learn, etc.
conda install numpy::numpy==1.24.3 \
              scikit-learn::scikit-learn==1.3.2 \
              pillow::pillow==10.1.0 \
              opencv::opencv-python-headless==4.8.1.78 \
              matplotlib seaborn pandas -y

echo "✅ Environnement cameradoc prêt!"
echo "Activez avec: conda activate cameradoc"
```

```bash
# Rendre exécutable et lancer
chmod +x setup_anaconda.sh
./setup_anaconda.sh
```

### 3. Conda-lock (garantir reproductibilité)

```bash
# Installer conda-lock
conda install -c conda-forge conda-lock

# Créer un fichier lock (exact versions)
conda-lock lock -f environment.yml

# Recréer avec les mêmes versions
conda-lock install conda-lock.yml
```

---

## 🐛 Troubleshooting

### Problème : "conda command not found"

**Solution :**
```bash
# Ajouter Anaconda au PATH (macOS/Linux)
export PATH="$HOME/anaconda3/bin:$PATH"

# OU sur Windows, utiliser Anaconda Prompt (pas PowerShell)
```

### Problème : "Could not solve for environment"

**Solution :**
```bash
# Forcer une version compatible
conda install tensorflow::tensorflow-gpu=2.14.0 --no-strict-channel-priority

# OU recréer l'environnement
conda env remove --name cameradoc
conda create -n cameradoc python=3.10
conda activate cameradoc
conda install tensorflow==2.14.0 --no-strict-channel-priority
```

### Problème : GPU pas détecté

**Solution :**
```bash
# Vérifier NVIDIA drivers
nvidia-smi

# Reinstaller CUDA/cuDNN
conda remove cuda-toolkit cudnn
conda install -c conda-forge cuda-toolkit=12.0 cudnn=8.6

# Reinstaller TensorFlow GPU
conda remove tensorflow::tensorflow-gpu
conda install tensorflow::tensorflow-gpu==2.14.0
```

### Problème : "MemoryError" pendant l'entraînement

**Solution :**
```python
# Dans le script train.py
import tensorflow as tf

# Activer memory growth
gpus = tf.config.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)

# OU réduire batch size
BATCH_SIZE = 8  # au lieu de 32
```

---

## 📊 Résumé des commandes principales

```bash
# ────────────────────────────────────────────
# CRÉATION & ACTIVATION
# ────────────────────────────────────────────
conda create -n cameradoc python=3.10
conda activate cameradoc

# ────────────────────────────────────────────
# INSTALLATION
# ────────────────────────────────────────────
conda install tensorflow==2.14.0
conda install numpy::numpy==1.24.3 scikit-learn::scikit-learn==1.3.2
conda install pillow::pillow==10.1.0 opencv::opencv-python-headless==4.8.1.78
conda install matplotlib seaborn pandas jupyter

# ────────────────────────────────────────────
# ENTRAÎNEMENT
# ────────────────────────────────────────────
python -m ai_models.symptom_classifier.train
python -m ai_models.malaria_detector.train
python -m ai_models.skin_analyzer.train

# ────────────────────────────────────────────
# MONITORING
# ────────────────────────────────────────────
tensorboard --logdir=logs/

# ────────────────────────────────────────────
# GESTION
# ────────────────────────────────────────────
conda env list
conda list
conda env export -n cameradoc > environment.yml
conda deactivate
```

---

## 🎓 Exemple complet (15 minutes)

```bash
# 1. Créer l'environnement (3 min)
conda create -n cameradoc python=3.10 -y
conda activate cameradoc

# 2. Installer TensorFlow (5 min)
conda install tensorflow==2.14.0 numpy::numpy==1.24.3 -y

# 3. Générer le dataset (1 min)
python scripts/generate_symptom_dataset.py

# 4. Entraîner (5 min)
python -m ai_models.symptom_classifier.train

# 5. Vérifier
python -c "from ai_models.symptom_classifier.predictor import SymptomPredictor; p = SymptomPredictor(); r = p.predict('fièvre'); print(f'✅ Modèle prêt: {r[0][\"label\"]}')"
```

**Résultat attendu :**
```
✅ Modèle prêt: Paludisme simple
```

---

## 💡 Bonnes pratiques

✅ **À faire :**
- Toujours activer l'environnement avant de travailler
- Exporter régulièrement votre `environment.yml`
- Créer des environnements séparés pour différents projets
- Utiliser Jupyter pour explorer et prototyper

❌ **À éviter :**
- Installer dans `base` (utiliser des envs)
- Mélanger pip et conda (choisir un)
- Oublier d'activer l'environnement
- Supprimer Anaconda sans backup

---

**Version** : 1.0  
**Last Updated** : 2026-06-05  
**Status** : ✅ Production Ready
