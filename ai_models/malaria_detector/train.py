"""
CamerDoc — Entraînement du détecteur de paludisme
Dataset recommandé : NIH Malaria Cell Images Dataset
  https://www.kaggle.com/datasets/iarunava/cell-images-for-detecting-malaria
Usage : python -m ai_models.malaria_detector.train
"""
import tensorflow as tf
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from .model import build_malaria_detector, unfreeze_top_layers
from .preprocessor import MalariaPreprocessor

DATA_PATH  = Path(__file__).parent / "data"
MODEL_SAVE = Path("ai_models/saved_models/malaria_detector")
IMG_SIZE   = 224
BATCH_SIZE = 32


def build_data_pipeline(image_dir: Path):
    """
    Construit le pipeline de données TF depuis un dossier :
    data/
      Parasitized/   ← images positives
      Uninfected/    ← images négatives
    """
    datagen = tf.keras.preprocessing.image.ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=20,
        horizontal_flip=True,
        vertical_flip=True,
        zoom_range=0.1,
        brightness_range=[0.8, 1.2],
        validation_split=0.2,
    )
    train_gen = datagen.flow_from_directory(
        str(image_dir),
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode="sparse",
        subset="training",
        shuffle=True,
    )
    val_gen = datagen.flow_from_directory(
        str(image_dir),
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode="sparse",
        subset="validation",
    )
    return train_gen, val_gen


def train():
    print("=== Entraînement du détecteur de paludisme ===")
    image_dir = DATA_PATH / "cell_images"

    if not image_dir.exists():
        print(f"Dataset introuvable : {image_dir}")
        print("Téléchargez le NIH Malaria Dataset et placez-le dans data/cell_images/")
        return

    train_gen, val_gen = build_data_pipeline(image_dir)
    print(f"Train : {train_gen.samples} images | Val : {val_gen.samples} images")

    # ── Phase 1 : entraîner uniquement le head ─────────────────────────────
    print("\nPhase 1 : Entraînement du head (base gelée)...")
    model = build_malaria_detector(trainable_base=False)

    callbacks_p1 = [
        tf.keras.callbacks.EarlyStopping(monitor="val_auc", patience=5,
                                         restore_best_weights=True, mode="max"),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=3),
        tf.keras.callbacks.ModelCheckpoint(str(MODEL_SAVE / "checkpoint_p1"),
                                           save_best_only=True, monitor="val_auc", mode="max"),
    ]
    model.fit(train_gen, validation_data=val_gen,
              epochs=15, callbacks=callbacks_p1)

    # ── Phase 2 : fine-tuning des dernières couches ───────────────────────
    print("\nPhase 2 : Fine-tuning (30 dernières couches dégelées)...")
    model = unfreeze_top_layers(model, n=30)

    callbacks_p2 = [
        tf.keras.callbacks.EarlyStopping(monitor="val_auc", patience=7,
                                         restore_best_weights=True, mode="max"),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=3),
        tf.keras.callbacks.ModelCheckpoint(str(MODEL_SAVE / "checkpoint_p2"),
                                           save_best_only=True, monitor="val_auc", mode="max"),
        tf.keras.callbacks.TensorBoard(log_dir="logs/malaria_detector"),
    ]
    model.fit(train_gen, validation_data=val_gen,
              epochs=20, callbacks=callbacks_p2)

    MODEL_SAVE.mkdir(parents=True, exist_ok=True)
    model.save(str(MODEL_SAVE))
    print(f"Modèle sauvegardé : {MODEL_SAVE}")


if __name__ == "__main__":
    train()
