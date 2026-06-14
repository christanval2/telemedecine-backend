"""
CamerDoc — Modèle CNN détection paludisme
Architecture : MobileNetV2 + Transfer Learning
"""
import tensorflow as tf
from tensorflow.keras import layers, Model
from tensorflow.keras.applications import MobileNetV2

IMG_SIZE    = 224
NUM_CLASSES = 2    # 0 = Négatif, 1 = Positif


def build_malaria_detector(
    img_size: int  = IMG_SIZE,
    trainable_base: bool = False,
) -> tf.keras.Model:
    """
    MobileNetV2 pré-entraîné sur ImageNet,
    fine-tuné pour la détection du paludisme.

    Phase 1 : base gelée, entraîner seulement le head
    Phase 2 : dégeler les 30 dernières couches, fine-tune complet
    """
    base_model = MobileNetV2(
        input_shape=(img_size, img_size, 3),
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = trainable_base

    inputs = tf.keras.Input(shape=(img_size, img_size, 3), name="image_input")
    x = base_model(inputs, training=False)
    x = layers.GlobalAveragePooling2D(name="gap")(x)
    x = layers.Dense(512, activation="relu", name="fc1")(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.5)(x)
    x = layers.Dense(256, activation="relu", name="fc2")(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(NUM_CLASSES, activation="softmax", name="output")(x)

    model = Model(inputs=inputs, outputs=outputs, name="malaria_detector")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss="sparse_categorical_crossentropy",
        metrics=[
            "accuracy",
            tf.keras.metrics.AUC(name="auc"),
            tf.keras.metrics.Precision(name="precision"),
            tf.keras.metrics.Recall(name="recall"),
        ],
    )
    return model


def unfreeze_top_layers(model: tf.keras.Model, n: int = 30):
    """Dégèle les n dernières couches pour le fine-tuning."""
    base = model.get_layer("mobilenetv2_1.00_224")
    base.trainable = True
    for layer in base.layers[:-n]:
        layer.trainable = False
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy", tf.keras.metrics.AUC(name="auc")],
    )
    return model
