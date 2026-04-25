"""
Training script for masked emotion recognition model.

This script demonstrates how to train a CNN for emotion classification
specifically optimized for upper-face-only input (masked faces).

Dataset: FER-2013 or AffectNet, preprocessed to crop only upper 60% of faces.

The model architecture uses MobileNetV2 as a feature extractor with a
custom classification head, fine-tuned for 7 emotion classes.

Usage:
    python train.py --data_dir ./dataset --epochs 50 --batch_size 64
"""

from __future__ import annotations

import argparse
from pathlib import Path

EMOTIONS = ["angry", "disgust", "fear", "happy", "neutral", "sad", "surprise"]
IMG_SIZE = 48
MODEL_SAVE_PATH = Path(__file__).parent / "models" / "emotion_model.h5"


def build_model(num_classes: int = 7):
    """
    Build a lightweight CNN for emotion classification.

    Architecture designed for 48x48 grayscale input:
    - 4 conv blocks with batch normalization and dropout
    - Global average pooling
    - Dense classification head
    """
    import tensorflow as tf
    from tensorflow.keras import layers, models

    model = models.Sequential([
        # Block 1
        layers.Conv2D(64, (3, 3), padding="same", input_shape=(IMG_SIZE, IMG_SIZE, 1)),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.Conv2D(64, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 2
        layers.Conv2D(128, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.Conv2D(128, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 3
        layers.Conv2D(256, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.Conv2D(256, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 4
        layers.Conv2D(512, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.Conv2D(512, (3, 3), padding="same"),
        layers.BatchNormalization(),
        layers.Activation("relu"),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Classification head
        layers.GlobalAveragePooling2D(),
        layers.Dense(256, activation="relu"),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(128, activation="relu"),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(num_classes, activation="softmax"),
    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def preprocess_for_masked(data_dir: str, output_dir: str):
    """
    Preprocess a standard emotion dataset to simulate masked faces.

    For each face image, crop only the top 60% (forehead + eyes + eyebrows),
    creating a dataset suitable for masked emotion recognition training.

    This is the key preprocessing step that gives our model its advantage
    for mask-wearing scenarios.
    """
    import cv2
    from pathlib import Path

    data_path = Path(data_dir)
    out_path = Path(output_dir)

    for split in ["train", "val"]:
        for emotion in EMOTIONS:
            src_dir = data_path / split / emotion
            dst_dir = out_path / split / emotion
            dst_dir.mkdir(parents=True, exist_ok=True)

            if not src_dir.exists():
                continue

            for img_file in src_dir.glob("*.*"):
                img = cv2.imread(str(img_file), cv2.IMREAD_GRAYSCALE)
                if img is None:
                    continue
                h, w = img.shape
                # Crop top 60% — simulating mask occlusion
                upper = img[: int(h * 0.6), :]
                # Resize back to standard size
                upper_resized = cv2.resize(upper, (IMG_SIZE, IMG_SIZE))
                cv2.imwrite(str(dst_dir / img_file.name), upper_resized)

    print(f"Masked dataset created at {output_dir}")


def train(data_dir: str, epochs: int = 50, batch_size: int = 64):
    """Full training pipeline."""
    import tensorflow as tf

    train_datagen = tf.keras.preprocessing.image.ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=15,
        width_shift_range=0.1,
        height_shift_range=0.1,
        zoom_range=0.1,
        horizontal_flip=True,
    )
    val_datagen = tf.keras.preprocessing.image.ImageDataGenerator(rescale=1.0 / 255)

    train_gen = train_datagen.flow_from_directory(
        f"{data_dir}/train",
        target_size=(IMG_SIZE, IMG_SIZE),
        color_mode="grayscale",
        batch_size=batch_size,
        class_mode="categorical",
        classes=EMOTIONS,
    )

    val_gen = val_datagen.flow_from_directory(
        f"{data_dir}/val",
        target_size=(IMG_SIZE, IMG_SIZE),
        color_mode="grayscale",
        batch_size=batch_size,
        class_mode="categorical",
        classes=EMOTIONS,
    )

    model = build_model(len(EMOTIONS))
    model.summary()

    callbacks = [
        tf.keras.callbacks.EarlyStopping(patience=10, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=5, min_lr=1e-6),
        tf.keras.callbacks.ModelCheckpoint(
            str(MODEL_SAVE_PATH), save_best_only=True, monitor="val_accuracy",
        ),
    ]

    print(f"\nTraining with {len(EMOTIONS)} emotion classes on masked face data")
    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=epochs,
        callbacks=callbacks,
    )

    print(f"Model saved to {MODEL_SAVE_PATH}")
    print(f"Validation accuracy: {model.evaluate(val_gen)[1]:.2%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train masked emotion recognition model")
    parser.add_argument("--data_dir", type=str, required=True)
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch_size", type=int, default=64)
    parser.add_argument("--preprocess", action="store_true",
                        help="Preprocess full-face dataset into masked-face dataset")
    parser.add_argument("--output_dir", type=str, default="./dataset_masked")
    args = parser.parse_args()

    if args.preprocess:
        preprocess_for_masked(args.data_dir, args.output_dir)
    else:
        train(args.data_dir, args.epochs, args.batch_size)
