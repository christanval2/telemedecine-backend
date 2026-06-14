"""
CamerDoc — Modèle CNN analyse dermatologique
Architecture : EfficientNetB0 + Transfer Learning
Classes : 8 pathologies cutanées courantes au Cameroun
"""
import tensorflow as tf
from tensorflow.keras import layers, Model
from tensorflow.keras.applications import EfficientNetB0

IMG_SIZE = 224

SKIN_CONDITIONS = [
    {"id": 0, "name": "plaie_infectee",      "label": "Plaie infectée",
     "urgency": "red",    "advice": "Nettoyez la plaie. Consultez un médecin rapidement."},
    {"id": 1, "name": "eruption_allergique", "label": "Éruption allergique",
     "urgency": "yellow", "advice": "Évitez l'allergène. Anti-histaminiques. Consultez si aggravation."},
    {"id": 2, "name": "teigne",              "label": "Teigne (mycose)",
     "urgency": "yellow", "advice": "Antifongique topique prescrit par médecin."},
    {"id": 3, "name": "gale",                "label": "Gale",
     "urgency": "yellow", "advice": "Traitement antiparasitaire. Lavage linge 60°C."},
    {"id": 4, "name": "abces",               "label": "Abcès cutané",
     "urgency": "red",    "advice": "Ne percez pas. Consultez un médecin rapidement."},
    {"id": 5, "name": "psoriasis",           "label": "Psoriasis",
     "urgency": "green",  "advice": "Consultez un dermatologue pour traitement adapté."},
    {"id": 6, "name": "eczema",              "label": "Eczéma",
     "urgency": "green",  "advice": "Crème hydratante. Évitez les irritants. Consultez si persistance."},
    {"id": 7, "name": "peau_normale",        "label": "Peau saine / Pas de pathologie détectée",
     "urgency": "green",  "advice": "Aucune pathologie détectée. Consultez si inquiétude persiste."},
]

NUM_CLASSES = len(SKIN_CONDITIONS)


def build_skin_analyzer(trainable_base: bool = False) -> tf.keras.Model:
    """
    EfficientNetB0 — plus efficace que MobileNetV2 pour la
    classification fine de textures cutanées.
    """
    base = EfficientNetB0(
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
    )
    base.trainable = trainable_base

    inputs = tf.keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3), name="skin_image")
    x = base(inputs, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(512, activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.5)(x)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(NUM_CLASSES, activation="softmax", name="output")(x)

    model = Model(inputs=inputs, outputs=outputs, name="skin_analyzer")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-4),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy", tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3")],
    )
    return model
