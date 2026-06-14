"""
CamerDoc — Entraînement du classificateur de symptômes
Usage : python -m ai_models.symptom_classifier.train
"""
import os
import json
import numpy as np
import tensorflow as tf
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from .model import build_symptom_classifier
from .preprocessor import SymptomPreprocessor
from .diseases import NUM_CLASSES, DISEASE_NAMES

DATA_PATH   = Path(__file__).parent / "data"
MODEL_SAVE  = Path("ai_models/saved_models/symptom_classifier")
EPOCHS      = 30
BATCH_SIZE  = 32


def load_dataset():
    """
    Charge le dataset d'entraînement.
    Format attendu : data/symptoms_dataset.json
    [{"text": "J'ai de la fièvre et des frissons depuis 2 jours",
      "label": 0}, ...]
    """
    dataset_path = DATA_PATH / "symptoms_dataset.json"
    if not dataset_path.exists():
        print("Dataset introuvable. Génération de données synthétiques...")
        return _generate_synthetic_data()
    with open(dataset_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    texts  = [item["text"] for item in data]
    labels = [item["label"] for item in data]
    return texts, labels


def _generate_synthetic_data():
    """
    Génère des données d'entraînement synthétiques basées sur
    les symptômes définis dans diseases.py.
    Utilisé pour le développement et les tests.
    """
    from .diseases import DISEASES
    import random
    texts, labels = [], []
    templates = [
        "J'ai {symptoms} depuis {days} jours",
        "Je souffre de {symptoms}",
        "Je ressens {symptoms} depuis hier",
        "Depuis {days} jours j'ai {symptoms}",
        "{symptoms} et {symptoms2} depuis {days} jours",
    ]
    for disease in DISEASES:
        symptoms_list = disease["symptoms"]
        for _ in range(150):
            template = random.choice(templates)
            s1 = random.choice(symptoms_list)
            s2 = random.choice(symptoms_list)
            text = template.format(
                symptoms=s1, symptoms2=s2,
                days=random.randint(1, 14)
            )
            texts.append(text)
            labels.append(disease["id"])
    return texts, labels


def train():
    print("=== Entraînement du classificateur de symptômes ===")
    texts, labels = load_dataset()
    print(f"Dataset chargé : {len(texts)} exemples, {NUM_CLASSES} classes")

    preprocessor = SymptomPreprocessor()
    preprocessor.fit(texts)
    preprocessor.save_tokenizer()

    X = preprocessor.encode_batch(texts)
    y = np.array(labels)

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Train : {len(X_train)} | Val : {len(X_val)}")

    # Poids des classes (gestion déséquilibre)
    class_weights = compute_class_weight("balanced", classes=np.unique(y_train), y=y_train)
    class_weight_dict = dict(enumerate(class_weights))

    model = build_symptom_classifier()
    model.summary()

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy", patience=5, restore_best_weights=True
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=3, min_lr=1e-6
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(MODEL_SAVE / "checkpoint"),
            save_best_only=True, monitor="val_accuracy"
        ),
        tf.keras.callbacks.TensorBoard(log_dir="logs/symptom_classifier"),
    ]

    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        class_weight=class_weight_dict,
        callbacks=callbacks,
    )

    MODEL_SAVE.mkdir(parents=True, exist_ok=True)
    model.save(str(MODEL_SAVE))
    print(f"Modèle sauvegardé : {MODEL_SAVE}")

    val_acc = max(history.history["val_accuracy"])
    print(f"Meilleure accuracy validation : {val_acc:.4f}")
    return history


if __name__ == "__main__":
    train()
