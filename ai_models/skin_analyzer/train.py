"""
CamerDoc — Entraînement du modèle d'analyse dermatologique
Dataset : HAM10000 (Skin Lesion Dataset) ou dataset local

Usage : python -m ai_models.skin_analyzer.train
"""
import tensorflow as tf
import numpy as np
from pathlib import Path
from .model import build_skin_analyzer, unfreeze_top_layers, NUM_CLASSES

DATA_PATH  = Path(__file__).parent / "data"
MODEL_SAVE = Path("ai_models/saved_models/skin_analyzer")
IMG_SIZE   = 224
BATCH_SIZE = 32


def build_data_pipeline(image_dir: Path):
    """Pipeline TF depuis un dossier :
       data/
         plaie_infectee/
         eruption_allergique/
         teigne/
         ...
    """
    datagen = tf.keras.preprocessing.image.ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=30,
        horizontal_flip=True,
        vertical_flip=False,
        zoom_range=0.15,
        brightness_range=[0.7, 1.3],
        shear_range=0.1,
        validation_split=0.2,
    )
    train_gen = datagen.flow_from_directory(
        str(image_dir),
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode="sparse",
        subset="training",
    )
    val_gen = datagen.flow_from_directory(
        str(image_dir),
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode="sparse",
        subset="validation",
    )
    return train_gen, val_gen


def unfreeze_top_layers(model: tf.keras.Model, n: int = 20):
    """Dégèle les n dernières couches pour fine-tuning."""
    base = model.get_layer("efficientnetb0")
    base.trainable = True
    for layer in base.layers[:-n]:
        layer.trainable = False
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def train():
    print("=== Entraînement analyseur dermatologique ===")
    image_dir = DATA_PATH / "skin_images"

    if not image_dir.exists():
        print(f"Dataset introuvable : {image_dir}")
        print(f"Créez des sous-dossiers dans {image_dir}/ avec les images par classe.")
        return

    train_gen, val_gen = build_data_pipeline(image_dir)
    print(f"Train: {train_gen.samples} | Val: {val_gen.samples}")

    # Phase 1 — head seulement
    model = build_skin_analyzer(trainable_base=False)
    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=7,
                                         restore_best_weights=True),
        tf.keras.callbacks.ModelCheckpoint(str(MODEL_SAVE / "ckpt_p1"),
                                           save_best_only=True, monitor="val_accuracy"),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=3),
        tf.keras.callbacks.TensorBoard(log_dir="logs/skin_analyzer"),
    ]
    model.fit(train_gen, validation_data=val_gen, epochs=20, callbacks=callbacks)

    # Phase 2 — fine-tuning
    model = unfreeze_top_layers(model, n=20)
    model.fit(train_gen, validation_data=val_gen, epochs=15, callbacks=callbacks)

    MODEL_SAVE.mkdir(parents=True, exist_ok=True)
    model.save(str(MODEL_SAVE))
    print(f"✅ Modèle sauvegardé : {MODEL_SAVE}")


if __name__ == "__main__":
    train()
