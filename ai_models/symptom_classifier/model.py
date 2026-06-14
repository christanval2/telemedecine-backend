"""
CamerDoc — Architecture du modèle de classification des symptômes
Modèle : Embedding + BiLSTM + Dense + Softmax
Entrée : séquence de tokens (texte symptômes)
Sortie : probabilités pour 20 maladies
"""
import tensorflow as tf
from tensorflow.keras import layers, Model, regularizers
from .diseases import NUM_CLASSES

VOCAB_SIZE    = 12000
EMBEDDING_DIM = 128
MAX_LENGTH    = 256


def build_symptom_classifier(
    vocab_size:    int = VOCAB_SIZE,
    embedding_dim: int = EMBEDDING_DIM,
    max_length:    int = MAX_LENGTH,
    num_classes:   int = NUM_CLASSES,
) -> tf.keras.Model:
    """
    Architecture BiLSTM pour la classification de symptômes.

    Couches :
      1. Embedding          : représentation vectorielle des mots
      2. SpatialDropout1D   : régularisation sur les embeddings
      3. BiLSTM (128)       : capture le contexte bidirectionnel
      4. BiLSTM (64)        : extraction features plus compacte
      5. Dense (256, relu)  : couche fully connected
      6. Dropout (0.4)      : régularisation
      7. Dense (128, relu)  : couche fully connected
      8. Dropout (0.3)      : régularisation
      9. Dense (softmax)    : probabilités de sortie
    """
    inputs = tf.keras.Input(shape=(max_length,), dtype=tf.int32, name="symptoms_input")

    # Embedding
    x = layers.Embedding(
        input_dim=vocab_size,
        output_dim=embedding_dim,
        mask_zero=True,
        name="embedding",
    )(inputs)
    x = layers.SpatialDropout1D(0.2)(x)

    # BiLSTM
    x = layers.Bidirectional(
        layers.LSTM(128, return_sequences=True, dropout=0.2, recurrent_dropout=0.1),
        name="bilstm_1",
    )(x)
    x = layers.Bidirectional(
        layers.LSTM(64, dropout=0.2),
        name="bilstm_2",
    )(x)

    # Fully connected
    x = layers.Dense(256, activation="relu",
                     kernel_regularizer=regularizers.l2(1e-4))(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.4)(x)

    x = layers.Dense(128, activation="relu",
                     kernel_regularizer=regularizers.l2(1e-4))(x)
    x = layers.Dropout(0.3)(x)

    outputs = layers.Dense(num_classes, activation="softmax", name="output")(x)

    model = Model(inputs=inputs, outputs=outputs, name="symptom_classifier")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy", tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3_acc")],
    )
    return model


def build_symptom_classifier_with_attention(
    vocab_size:  int = VOCAB_SIZE,
    max_length:  int = MAX_LENGTH,
    num_classes: int = NUM_CLASSES,
) -> tf.keras.Model:
    """
    Version améliorée avec mécanisme d'attention.
    Identifie quels mots ont le plus d'influence sur le diagnostic.
    """
    inputs = tf.keras.Input(shape=(max_length,), dtype=tf.int32, name="symptoms_input")

    x = layers.Embedding(vocab_size, 128, mask_zero=True)(inputs)
    x = layers.SpatialDropout1D(0.2)(x)

    # Transformer block simplifié
    attn_out = layers.MultiHeadAttention(num_heads=4, key_dim=32)(x, x)
    x        = layers.Add()([x, attn_out])
    x        = layers.LayerNormalization()(x)

    x = layers.Bidirectional(layers.LSTM(128, return_sequences=True))(x)
    x = layers.GlobalAveragePooling1D()(x)

    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(0.4)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)

    model = Model(inputs=inputs, outputs=outputs, name="symptom_classifier_attention")
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model
