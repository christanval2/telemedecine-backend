# 🤖 Guide Complet IA CamerDoc — Modèles + Entraînement + API

---

## 📑 Table des Matières

1. [Architecture Globale](#architecture-globale)
2. [1. Symptom Classifier](#1-symptom-classifier)
3. [2. Malaria Detector](#2-malaria-detector)
4. [3. Skin Analyzer](#3-skin-analyzer)
5. [4. OCR Engine](#4-ocr-engine)
6. [5. Lab Analyzer](#5-lab-analyzer)
7. [Intégration API](#intégration-api)
8. [Orchestration & Cache](#orchestration--cache)
9. [Workflows d'Entraînement](#workflows-dentraînement)
10. [Commandes de Production](#commandes-de-production)

---

## Architecture Globale

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT (Frontend)                       │
├─────────────────────────────────────────────────────────────────┤
│
│  [POST] /api/ai/symptom-check/
│  [POST] /api/ai/malaria-detection/
│  [POST] /api/ai/skin-analysis/
│  [POST] /api/ai/ocr-prescription/
│  [POST] /api/ai/lab-result/
│  [GET]  /api/ai/history/
│
├─────────────────────────────────────────────────────────────────┤
│                      Django REST APIViews                       │
│         (apps/ai_engine/views.py)                              │
├─────────────────────────────────────────────────────────────────┤
│                        AIService                                │
│   Orchestrateur central (services.py)                           │
├─────────────────────────────────────────────────────────────────┤
│                      5 Predictors                               │
│  ┌──────────┬──────────┬──────────┬──────────┬──────────┐      │
│  │ Symptom  │ Malaria  │  Skin    │   OCR    │   Lab    │      │
│  │Classifier│ Detector │ Analyzer │  Engine  │ Analyzer │      │
│  └──────────┴──────────┴──────────┴──────────┴──────────┘      │
├─────────────────────────────────────────────────────────────────┤
│                    TensorFlow Models                            │
│   (ai_models/saved_models/)                                     │
├─────────────────────────────────────────────────────────────────┤
│                      Database (PostgreSQL)                      │
│   AISymptomSession, MedicalImage, AIImageAnalysis              │
└─────────────────────────────────────────────────────────────────┘
```

---

# 1. SYMPTOM CLASSIFIER — Diagnostic Texte

## 🏗️ Architecture

**Type** : BiLSTM bidirectionnel (NLP pour séquences)
**Input** : Texte symptômes (jusqu'à 256 tokens)
**Output** : Probabilités pour 20 maladies

### Couches

```
Input: (batch_size, 256) - séquence de tokens entiers
  ↓
Embedding (vocab_size=12000, dims=128)
  → Convertit mots en vecteurs denses
  ↓
SpatialDropout1D (0.2)
  → Régularisation au niveau spatial
  ↓
Bidirectional LSTM (128 units, return_sequences=True)
  → Capture contexte avant/après
  → dropout=0.2, recurrent_dropout=0.1
  ↓
Bidirectional LSTM (64 units)
  → Fusion contexte bidirectionnel
  ↓
Dense (256, ReLU) + BatchNormalization + Dropout(0.4)
  → Feature extraction
  ↓
Dense (128, ReLU) + Dropout(0.3)
  → Compression dimensionnalité
  ↓
Dense (20, Softmax)
  → Probabilités pour chaque maladie [0-1]
```

### Hyperparamètres

```python
VOCAB_SIZE       = 12000      # Max mots distincts
EMBEDDING_DIM    = 128        # Dimension vecteurs
MAX_LENGTH       = 256        # Séquence max
EPOCHS           = 30
BATCH_SIZE       = 32
Optimizer        = Adam (lr=1e-3)
Loss             = Sparse Categorical Crossentropy
Metrics          = Accuracy, Top-3 Accuracy
```

### Données d'Entraînement

**Format** : `data/symptoms_dataset.json`
```json
[
  {
    "text": "J'ai de la fièvre et des frissons depuis 2 jours",
    "label": 0  // ID maladie
  },
  ...
]
```

**Génération Synthétique** (si dataset vide)
- 20 maladies × 150 exemples = 3000 textes
- Templates variés :
  - "J'ai {symptoms} depuis {days} jours"
  - "Je souffre de {symptoms}"
  - "{symptoms} et {symptoms2} depuis {days} jours"

### Prétraitement Texte

```python
Pipeline: normalize → expand_synonyms → remove_stop_words → tokenize

1. normalize_text(text)
   - minuscules
   - suppression accents
   - suppression ponctuation
   - consolidation espaces
   
2. expand_synonyms(text)
   - "fièvre" ← ["temperature", "chaud", "37°C"]
   - "maux de tête" ← ["céphalée", "cephalee", "tête qui tourne"]
   - "vomissements" ← ["vomir", "nausée", "je vomis"]
   - (10+ groupes de synonymes)
   
3. remove_stop_words(tokens)
   - Supprime : "je", "ai", "un", "le", "la", "de", "et", etc.
   - Garde seulement tokens > 2 caractères
   
4. tokenize(text)
   - Split par espaces
   
5. Padding/Truncating
   - Séquences < 256 tokens : padding "post"
   - Séquences > 256 tokens : truncating "post"
```

### Entraînement

**Fichier** : `ai_models/symptom_classifier/train.py`

```python
def train():
    # 1. Charger données
    texts, labels = load_dataset()
    
    # 2. Fit tokenizer
    preprocessor = SymptomPreprocessor()
    preprocessor.fit(texts)
    preprocessor.save_tokenizer()
    
    # 3. Encoder
    X = preprocessor.encode_batch(texts)
    y = np.array(labels)
    
    # 4. Split 80/20
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, stratify=y
    )
    
    # 5. Class weights (gestion déséquilibre)
    class_weights = compute_class_weight("balanced", 
                                          classes=np.unique(y_train), 
                                          y=y_train)
    
    # 6. Build & fit
    model = build_symptom_classifier()
    model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=30,
        batch_size=32,
        class_weight=class_weights,
        callbacks=[
            EarlyStopping(monitor='val_accuracy', patience=5),
            ReduceLROnPlateau(factor=0.5, patience=3),
            ModelCheckpoint(save_best_only=True),
            TensorBoard()
        ]
    )
    
    model.save(MODEL_SAVE)
```

### Prédiction

**Fichier** : `ai_models/symptom_classifier/predictor.py`

```python
class SymptomPredictor:
    
    def predict(symptoms_text: str) -> list[dict]:
        # 1. Prétraitement
        encoded = preprocessor.encode(symptoms_text)
        
        # 2. Prédiction
        probabilities = model.predict(encoded)[0]  # shape (20,)
        
        # 3. Top-K
        top_indices = np.argsort(probabilities)[::-1][:5]
        
        # 4. Structuration
        results = []
        for rank, idx in enumerate(top_indices):
            prob = probabilities[idx]
            if prob < CONFIDENCE_THRESHOLD (0.05):
                break
            disease = DISEASE_BY_ID[idx]
            results.append({
                "rank": rank + 1,
                "disease": disease["name"],
                "label": disease["label"],
                "icd10": disease["icd10"],
                "probability": round(prob, 4),
                "percentage": round(prob * 100, 1),
                "urgency": disease["urgency"],
                "first_aid": disease["first_aid"],
                "specialist": disease["specialist"],
            })
        
        return results
```

### Sortie Exemple

```json
[
  {
    "rank": 1,
    "disease": "paludisme_simple",
    "label": "Paludisme simple",
    "icd10": "B50",
    "probability": 0.8734,
    "percentage": 87.3,
    "urgency": "yellow",
    "first_aid": "Consultez un médecin rapidement. Évitez l'automédication.",
    "specialist": "Médecin généraliste",
    "metadata": {
      "duration_days": 2,
      "severity": "moderate"
    }
  },
  {
    "rank": 2,
    "disease": "grippe",
    "label": "Grippe",
    "icd10": "J10",
    "probability": 0.0892,
    "percentage": 8.9,
    "urgency": "green",
    "first_aid": "Repos, hydratation, paracétamol.",
    "specialist": "Médecin généraliste"
  }
]
```

---

# 2. MALARIA DETECTOR — Vision pour Lames

## 🏗️ Architecture

**Type** : MobileNetV2 + Transfer Learning
**Base** : ImageNet pré-entraîné, 3.5M paramètres
**Input** : Image 224×224 RGB (lame microscopique)
**Output** : Binaire — Négatif (0) ou Positif (1)

### Couches

```
Input: (1, 224, 224, 3)
  ↓
MobileNetV2 Base (ImageNet pre-trained, FROZEN)
  ↓ GlobalAveragePooling2D
  → shape: (1280,)
  ↓
Dense (512, ReLU) + BatchNorm + Dropout(0.5)
  ↓
Dense (256, ReLU) + Dropout(0.3)
  ↓
Dense (2, Softmax)
  → [P(négatif), P(positif)]
```

### Hyperparamètres

```python
IMG_SIZE    = 224
NUM_CLASSES = 2
BATCH_SIZE  = 32

Phase 1 (base gelée):
  - epochs: 15
  - optimizer: Adam(lr=1e-4)
  - trainable_base: False

Phase 2 (fine-tuning 30 dernières couches):
  - epochs: 20
  - optimizer: Adam(lr=1e-5)
  - trainable_base: True (top 30 layers)

Metrics: Accuracy, AUC, Precision, Recall
```

### Dataset

**Source** : [NIH Malaria Cell Images](https://www.kaggle.com/datasets/iarunava/cell-images-for-detecting-malaria)

```
data/cell_images/
  ├─ Parasitized/     ← images positives (~13,000)
  └─ Uninfected/      ← images négatives (~13,000)
```

### Data Augmentation

```python
ImageDataGenerator(
    rescale=1/255,
    rotation_range=20,         # Rotations ±20°
    horizontal_flip=True,      # Symétrie horizontal
    vertical_flip=True,        # Symétrie vertical
    zoom_range=0.1,            # Zoom ±10%
    brightness_range=[0.8, 1.2],
    validation_split=0.2       # 80/20 train/val
)
```

### Prétraitement Image

```python
Pipeline complet:

1. load_image_from_file(image_file)
   - Django InMemoryUploadedFile → PIL → numpy
   - Conversion RGB si nécessaire
   
2. enhance_microscope_image(image)
   - Contrast: ×1.5
   - Sharpness: ×2.0
   - Brightness: ×1.1
   → Améliore détection parasites
   
3. resize_image(image, (224, 224))
   - LANCZOS interpolation
   
4. normalize(image)
   - Division par 255 → [0, 1]
   
5. add_batch_dim(image)
   - (224, 224, 3) → (1, 224, 224, 3)
```

### Entraînement

**Fichier** : `ai_models/malaria_detector/train.py`

```python
def train():
    # 1. Pipeline données
    train_gen, val_gen = build_data_pipeline(image_dir)
    
    # ─── Phase 1: Head seulement ───────────────────────
    model = build_malaria_detector(trainable_base=False)
    
    callbacks_p1 = [
        EarlyStopping(monitor='val_auc', patience=5, mode='max'),
        ReduceLROnPlateau(monitor='val_loss', factor=0.3, patience=3),
        ModelCheckpoint(save_best_only=True, monitor='val_auc', mode='max'),
    ]
    
    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=15,
        callbacks=callbacks_p1
    )
    
    # ─── Phase 2: Fine-tuning ───────────────────────
    model = unfreeze_top_layers(model, n=30)
    
    callbacks_p2 = [
        EarlyStopping(monitor='val_auc', patience=7, mode='max'),
        ReduceLROnPlateau(monitor='val_loss', factor=0.3, patience=3),
        ModelCheckpoint(save_best_only=True, monitor='val_auc', mode='max'),
        TensorBoard(log_dir='logs/malaria_detector'),
    ]
    
    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=20,
        callbacks=callbacks_p2
    )
    
    model.save(MODEL_SAVE)
```

### Prédiction

**Fichier** : `ai_models/malaria_detector/predictor.py`

```python
class MalariaPredictor:
    
    POSITIVE_THRESHOLD = 0.65
    
    def predict(image_file) -> dict:
        # 1. Prétraitement
        img = preprocessor.process(image_file)  # (1, 224, 224, 3)
        
        # 2. Prédiction
        probs = model.predict(img)[0]  # [P(neg), P(pos)]
        prob_negative = probs[0]
        prob_positive = probs[1]
        
        # 3. Décision
        is_positive = prob_positive >= POSITIVE_THRESHOLD
        
        # 4. Analyses supplémentaires
        plasmodium_type = detect_plasmodium_type(prob_positive)
        parasitemia_rate = estimate_parasitemia(prob_positive)
        recommendation = get_recommendation(is_positive, prob_positive)
        
        return {
            "is_positive": is_positive,
            "confidence": round(prob_positive if is_positive else prob_negative, 4),
            "prob_positive": round(prob_positive * 100, 1),
            "prob_negative": round(prob_negative * 100, 1),
            "plasmodium_type": plasmodium_type,
            "parasitemia_rate": parasitemia_rate,
            "recommendation": recommendation
        }
    
    def _detect_plasmodium_type(prob: float) -> str:
        if prob > 0.90: return "P. falciparum (probable)"
        if prob > 0.75: return "P. falciparum ou P. malariae"
        return "Type indéterminé — analyse microscopique recommandée"
    
    def _estimate_parasitemia(prob: float) -> str:
        if prob > 0.92: return "Élevée (> 5%) — paludisme grave possible"
        if prob > 0.80: return "Modérée (1 - 5%)"
        return "Faible (< 1%)"
```

### Sortie Exemple

```json
{
  "is_positive": true,
  "confidence": 0.92,
  "prob_positive": 92.1,
  "prob_negative": 7.9,
  "plasmodium_type": "P. falciparum (probable)",
  "parasitemia_rate": "Élevée (> 5%) — paludisme grave possible",
  "recommendation": "URGENT. Test très positif. Rendez-vous immédiatement chez un médecin..."
}
```

---

# 3. SKIN ANALYZER — Vision Dermatologique

## 🏗️ Architecture

**Type** : EfficientNetB0 + Transfer Learning
**Base** : ImageNet pré-entraîné, 5.3M paramètres
**Input** : Image 224×224 RGB (photo peau)
**Output** : 8 pathologies cutanées

### 8 Conditions

```
0 → Plaie infectée (🔴 Red) — "Ne percez pas. Consultez un médecin rapidement."
1 → Éruption allergique (🟡 Yellow) — "Évitez l'allergène. Anti-histaminiques."
2 → Teigne/Mycose (🟡 Yellow) — "Antifongique topique prescrit par médecin."
3 → Gale (🟡 Yellow) — "Traitement antiparasitaire. Lavage linge 60°C."
4 → Abcès cutané (🔴 Red) — "Ne percez pas. Consultez rapidement."
5 → Psoriasis (🟢 Green) — "Consultez un dermatologue pour traitement adapté."
6 → Eczéma (🟢 Green) — "Crème hydratante. Évitez les irritants."
7 → Peau saine (🟢 Green) — "Aucune pathologie détectée."
```

### Pourquoi EfficientNetB0?

- ✅ **Meilleure accuracy** que MobileNetV2 sur images médicales
- ✅ **Paramètres compacts** : 5.3M (vs 3.5M MobileNetV2)
- ✅ **Textures fines** : optimisé pour détails dermatologiques
- ✅ **Scalabilité** : EfficientNetB0-B7 pour trade-off perf/vitesse

### Data Augmentation (Plus agressif)

```python
ImageDataGenerator(
    rescale=1/255,
    rotation_range=30,         # Rotations ±30° (plus varié)
    horizontal_flip=True,
    vertical_flip=False,       # Pas de flip vertical (peau)
    zoom_range=0.15,           # Zoom ±15%
    brightness_range=[0.7, 1.3],
    shear_range=0.1,
    validation_split=0.2
)
```

### Entraînement

**Fichier** : `ai_models/skin_analyzer/train.py`

```python
def train():
    train_gen, val_gen = build_data_pipeline(image_dir)
    
    # Phase 1
    model = build_skin_analyzer(trainable_base=False)
    callbacks = [
        EarlyStopping(monitor='val_accuracy', patience=7),
        ModelCheckpoint(save_best_only=True, monitor='val_accuracy'),
        ReduceLROnPlateau(factor=0.3, patience=3),
        TensorBoard(log_dir='logs/skin_analyzer'),
    ]
    model.fit(train_gen, validation_data=val_gen, epochs=20, callbacks=callbacks)
    
    # Phase 2
    model = unfreeze_top_layers(model, n=20)
    model.fit(train_gen, validation_data=val_gen, epochs=15, callbacks=callbacks)
    
    model.save(MODEL_SAVE)
```

### Prédiction

```python
def predict(image_file) -> dict:
    img = preprocessor.process(image_file)
    probs = model.predict(img)[0]
    
    top3_indices = np.argsort(probs)[::-1][:3]
    results = []
    for idx in top3_indices:
        prob = probs[idx]
        if prob < 0.05: break
        condition = SKIN_CONDITIONS[idx]
        results.append({
            "condition": condition["name"],
            "label": condition["label"],
            "probability": round(prob * 100, 1)
        })
    
    top_condition = SKIN_CONDITIONS[top3_indices[0]]
    return {
        "detected_condition": top_condition["name"],
        "label": top_condition["label"],
        "confidence": round(probs[top3_indices[0]] * 100, 1),
        "urgency": top_condition["urgency"],
        "advice": top_condition["advice"],
        "top3": results,
    }
```

---

# 4. OCR ENGINE — Extraction Ordonnances

## 🏗️ Architecture

**Type** : Tesseract OCR + NLP Pipeline
**Input** : Image ordonnance (manuscrite ou imprimée)
**Output** : Texte structuré (médicaments, dosages)

### Pipeline

```
Image brute
  ↓
Prétraitement (OCRPreprocessor)
  - Deskew (redressement perspective)
  - Denoising (débruitage NLM)
  - Adaptive threshold (binarisation)
  ↓
Tesseract OCR
  - Engine: LSTM (OEM 3)
  - Page segmentation: 6 (bloc texte uniforme)
  - Langues: FR + EN
  - Extraction confiance par mot
  ↓
Nettoyage Texte (clean_ocr_text)
  - Corrige: "Mq"→"Mg", "c9"→"cp", "0"→"0", "l"→"1"
  - Consolide sauts lignes
  ↓
Parsing Structuré (PrescriptionParser)
  - Regex: noms médicaments
  - Regex: dosages (mg, ml, cp)
  - Regex: fréquences (1x/jour, 2 fois, etc.)
  - Regex: dates
  ↓
JSON Structuré
```

### Configurations Tesseract

```python
CONFIGS = {
    "handwritten": "--oem 3 --psm 6 -l fra+eng",
    "printed":     "--oem 3 --psm 6 -l fra+eng",
    "digits_only": "--oem 3 --psm 7 -c tessedit_char_whitelist=0123456789.,",
    "single_col":  "--oem 3 --psm 4 -l fra+eng",
}
```

### Prétraitement Image

```python
class OCRPreprocessor:
    
    def process(image_file) -> np.ndarray:
        img = load_image_from_file(image_file)
        img = deskew_image(img)
        img = remove_noise(img)
        img = adaptive_threshold(img)
        return img  # Image binaire
```

### Extraction

```python
class OCRExtractor:
    
    def extract(image_file) -> dict:
        try:
            binary = preprocessor.process(image_file)
            pil_img = Image.fromarray(binary)
            
            data = pytesseract.image_to_data(
                pil_img, 
                config=TESSERACT_CONFIG,
                output_type=pytesseract.Output.DICT
            )
            
            raw_text = _build_text(data)
            confidence = _compute_confidence(data)
            cleaned = clean_ocr_text(raw_text)
            parsed = parser.parse(cleaned)
            
            return {
                "raw_text": raw_text,
                "cleaned_text": cleaned,
                "confidence": round(confidence, 3),
                **parsed
            }
        except Exception as e:
            return {"error": str(e), "medications": []}
```

### Sortie Exemple

```json
{
  "raw_text": "Rx Amoxicilline 500mg 3x/jour 7j",
  "cleaned_text": "Rx Amoxicilline 500mg 3x/jour 7j",
  "confidence": 0.892,
  "doctor_name": "Dr. Jean Dupont",
  "patient_name": "Nkomo Alain",
  "date": "2026-06-05",
  "medications": [
    {
      "name": "Amoxicilline",
      "dose": "500mg",
      "frequency": "3x/jour",
      "duration": "7 jours"
    }
  ],
  "warnings": []
}
```

---

# 5. LAB ANALYZER — Résultats Labo

## 🏗️ Architecture

**Type** : Hybride (OCR + CV2 + Regex + Rules + NLP)
**Input** : Photo résultat labo
**Output** : Valeurs parsées + Interprétation clinique

### Pipeline

```
Image résultat labo
  ↓
1. Vision (LabVisionModel)
  - Détecte régions (CV2 contours)
  ↓
2. OCR (Tesseract)
  - Extrait texte
  ↓
3. Regex Patterns
  - "glucose" → 95 mg/dL
  ↓
4. Comparison Rules
  - NORMAL / LOW / HIGH / CRITICAL
  ↓
5. NLP Summary
  - Résumé clinique
  ↓
JSON
```

### Valeurs de Référence (50+)

```python
REFERENCE_VALUES = {
    "glucose_fasting": {"min": 70, "max": 100, "unit": "mg/dL"},
    "hemoglobin": {"min": 12.0, "max": 17.5, "unit": "g/dL"},
    "hdl": {"min": 40, "max": 100, "unit": "mg/dL"},
    "ldl": {"min": 0, "max": 100, "unit": "mg/dL"},
    "white_blood_cells": {"min": 4.5, "max": 11.0, "unit": "10³/µL"},
    "platelets": {"min": 150, "max": 400, "unit": "10³/µL"},
    "alt": {"min": 0, "max": 44, "unit": "U/L"},
    "ast": {"min": 0, "max": 40, "unit": "U/L"},
    "creatinine": {"min": 0.6, "max": 1.2, "unit": "mg/dL"},
    "urea": {"min": 7, "max": 20, "unit": "mg/dL"},
}
```

### Détection Régions (OpenCV)

```python
def detect_regions(image) -> list:
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    _, thresh = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL,
                                     cv2.CHAIN_APPROX_SIMPLE)
    regions = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if w > 100 and h > 15:
            regions.append((x, y, w, h, "text_block"))
    return sorted(regions, key=lambda r: (r[1], r[0]))
```

### Sortie Exemple

```json
{
  "image_id": 456,
  "values": {
    "glucose": {
      "value": 115,
      "unit": "mg/dL",
      "status": "ELEVATED",
      "reference": "70-100"
    },
    "hemoglobin": {
      "value": 13.5,
      "unit": "g/dL",
      "status": "NORMAL",
      "reference": "12.0-17.5"
    }
  },
  "abnormalities": [
    "Hyperglycémie légère (115 mg/dL)"
  ],
  "clinical_summary": "Glycémie légèrement élevée. À jeun?",
  "recommendations": ["Repeater test glycémie à jeun"]
}
```

---

# Intégration API

## 🔌 Endpoints

### 1. Symptom Check

```http
POST /api/ai/symptom-check/
Content-Type: application/json
Authorization: Bearer {token}

{
  "symptoms_text": "J'ai de la fièvre et des frissons depuis 2 jours",
  "context": {
    "age": 35,
    "gender": "M"
  }
}

Response 200:
{
  "session_id": 123,
  "diagnoses": [{
    "rank": 1,
    "disease": "paludisme_simple",
    "label": "Paludisme simple",
    "probability": 0.8734,
    "percentage": 87.3,
    "urgency": "yellow"
  }],
  "urgency_level": "yellow",
  "urgency_label": "Modéré — Consultation médicale recommandée",
  "advice": "Prenez rendez-vous avec un médecin dans les 24h.",
  "created_at": "2026-06-05T13:21:02Z"
}
```

### 2. Malaria Detection

```http
POST /api/ai/malaria-detection/
Content-Type: multipart/form-data
Authorization: Bearer {token}

image: <file>

Response 200:
{
  "image_id": 456,
  "is_positive": true,
  "confidence": 0.92,
  "plasmodium_type": "P. falciparum (probable)",
  "parasitemia_rate": "Élevée (> 5%)",
  "recommendation": "URGENT..."
}
```

### 3. Skin Analysis

```http
POST /api/ai/skin-analysis/
Content-Type: multipart/form-data

image: <file>

Response 200:
{
  "image_id": 789,
  "detected_condition": "teigne",
  "confidence": 78.5,
  "urgency": "yellow",
  "top3": [...]
}
```

### 4. OCR Prescription

```http
POST /api/ai/ocr-prescription/
Content-Type: multipart/form-data

image: <file>

Response 200:
{
  "confidence": 0.892,
  "medications": [{
    "name": "Amoxicilline",
    "dose": "500mg",
    "frequency": "3x/jour",
    "duration": "7 jours"
  }]
}
```

### 5. Lab Result

```http
POST /api/ai/lab-result/
Content-Type: multipart/form-data

image: <file>

Response 200:
{
  "values": {
    "glucose": {"value": 115, "status": "ELEVATED"}
  },
  "abnormalities": ["Hyperglycémie légère"],
  "recommendations": ["Repeater test"]
}
```

### 6. History

```http
GET /api/ai/history/

Response 200:
[
  {
    "id": 123,
    "symptoms_text": "Fièvre",
    "diagnoses": [...]
  }
]
```

---

# Orchestration & Cache

## 🎯 AIService

```python
class AIService:
    def __init__(self):
        self.symptom_predictor  = SymptomPredictor()
        self.malaria_predictor  = MalariaPredictor()
        self.ocr_extractor      = OCRExtractor()
        self.skin_predictor     = SkinPredictor()
        self.lab_parser         = LabParser()
    
    def analyze_symptoms(patient, symptoms_text, context=None):
        session = AISymptomSession.objects.create(
            patient=patient,
            symptoms_text=symptoms_text,
            context_data=context or {}
        )
        predictions = self.symptom_predictor.predict(symptoms_text)
        urgency = self._compute_urgency(predictions)
        session.ai_raw_output = {'predictions': predictions, 'urgency': urgency}
        session.save()
        return {...}
    
    def _compute_urgency(predictions):
        CRITICAL = ['méningite', 'septicémie', 'avc']
        RED = ['paludisme grave', 'choléra', 'pneumonie sévère', 'appendicite']
        YELLOW = ['paludisme simple', 'typhoïde', 'pneumonie légère']
        top_disease = predictions[0]['disease'].lower() if predictions else ''
        if any(d in top_disease for d in CRITICAL): return 'critical'
        if any(d in top_disease for d in RED):      return 'red'
        if any(d in top_disease for d in YELLOW):   return 'yellow'
        return 'green'
```

## 💾 ModelLoader (Singleton)

```python
class ModelLoader:
    _model_cache: dict = {}
    
    @staticmethod
    def load(model_path: str | Path) -> tf.keras.Model:
        path = str(model_path)
        if path in _model_cache:
            return _model_cache[path]
        if not Path(path).exists():
            return ModelLoader._dummy_model()
        try:
            model = tf.keras.models.load_model(path)
            _model_cache[path] = model
            return model
        except Exception as e:
            logger.error(f"Erreur: {e}")
            return ModelLoader._dummy_model()
    
    @staticmethod
    def clear_cache():
        _model_cache.clear()
```

## 🔄 Celery Tasks

```python
@shared_task(bind=True, max_retries=3)
def analyze_symptoms_async(self, session_id: int):
    try:
        session = AISymptomSession.objects.get(id=session_id)
        if session.ai_raw_output:
            return "Déjà analysé"
        svc = AIService()
        result = svc.analyze_symptoms(
            patient=session.patient,
            symptoms_text=session.symptoms_text,
            context=session.context_data,
        )
        return result
    except Exception as exc:
        raise self.retry(exc=exc, countdown=30)

@shared_task
def cleanup_old_medical_images():
    cutoff = timezone.now() - timedelta(days=365)
    orphans = MedicalImage.objects.filter(
        created_at__lt=cutoff
    ).exclude(
        id__in=AIImageAnalysis.objects.values_list("image_id", flat=True)
    )
    count = orphans.count()
    orphans.delete()
    return f"{count} images supprimées"
```

---

# Workflows d'Entraînement

## 📊 Entraîner Symptom Classifier

```bash
# 1. Données
# data/symptoms_dataset.json ou synthétique auto

# 2. Entraîner
python -m ai_models.symptom_classifier.train

# Output: saved_models/symptom_classifier/, logs/symptom_classifier/

# 3. TensorBoard
tensorboard --logdir=logs/symptom_classifier
```

## 📊 Entraîner Malaria Detector

```bash
# 1. Dataset NIH Malaria
# https://www.kaggle.com/datasets/iarunava/cell-images-for-detecting-malaria
# Structure:
# ai_models/malaria_detector/data/cell_images/
#   ├─ Parasitized/
#   └─ Uninfected/

# 2. Entraîner
python -m ai_models.malaria_detector.train

# Phase 1: Base gelée (15 epochs)
# Phase 2: Fine-tuning 30 couches (20 epochs)
```

## 📊 Entraîner Skin Analyzer

```bash
# 1. Dataset local
# ai_models/skin_analyzer/data/skin_images/
#   ├─ plaie_infectee/
#   ├─ eruption_allergique/
#   ├─ teigne/
#   ├─ gale/
#   ├─ abces/
#   ├─ psoriasis/
#   ├─ eczema/
#   └─ peau_normale/

# 2. Entraîner
python -m ai_models.skin_analyzer.train
```

---

# Commandes de Production

## ⚙️ Configuration Django

```python
# settings.py

SYMPTOM_CLASSIFIER_PATH    = "ai_models/saved_models/symptom_classifier"
MALARIA_DETECTOR_PATH      = "ai_models/saved_models/malaria_detector"
SKIN_ANALYZER_PATH         = "ai_models/saved_models/skin_analyzer"
OCR_ENGINE_PATH            = "ai_models/ocr_engine"
LAB_ANALYZER_PATH          = "ai_models/lab_analyzer"

AI_MAX_DIAGNOSES           = 5
SYMPTOM_CONFIDENCE_THRESHOLD = 0.05

MEDIA_ROOT    = "/app/media"
MEDIA_URL     = "/media/"
DEFAULT_FILE_STORAGE = "storages.backends.cloudinary_storage.CloudinaryStorage"

CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": "redis://redis:6379/0",
    }
}
```

## 🚀 Déploiement Docker

```dockerfile
FROM tensorflow/tensorflow:2.14-gpu

WORKDIR /app

RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libsm6 libxext6 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput

CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "cameradoc.asgi:application"]
```

```bash
# docker-compose up -d
```

## ✅ Tests

```bash
pytest ai_models/tests/test_symptom_classifier.py -v
pytest ai_models/tests/test_malaria_detector.py -v
pytest ai_models/tests/test_ocr_engine.py -v

pytest apps/ai_engine/tests.py -v

pytest --cov=apps/ai_engine --cov-report=html
```

## 📈 Monitoring

```bash
# Logs
celery -A cameradoc worker -l debug
tail -f /var/log/cameradoc/django.log

# TensorBoard
tensorboard --logdir=logs/

# Redis
redis-cli INFO stats

# Health
curl http://localhost:8000/api/health/
```

---

## 🎓 Résumé Rapide

| Modèle | Input | Output | Framework | Base |
|--------|-------|--------|-----------|------|
| **Symptom** | Texte (256 tokens) | 20 maladies | TF BiLSTM | CustomLSTM |
| **Malaria** | Image (224×224) | Binaire | TF CNN | MobileNetV2 |
| **Skin** | Image (224×224) | 8 pathologies | TF CNN | EfficientNetB0 |
| **OCR** | Image doc | JSON structuré | Tesseract | LSTM+NLP |
| **Lab** | Image résultat | Valeurs parsées | CV2+Regex | Hybrid |

---

**Version** : 1.0  
**Last Updated** : 2026-06-05  
**Author** : CamerDoc AI Team
