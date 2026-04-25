"""
Training script for EfficientNetB0 food classifier.

This script demonstrates how to fine-tune EfficientNetB0 on a custom food dataset
that includes Uzbek cuisine classes alongside international foods.

Dataset structure expected:
    dataset/
    ├── train/
    │   ├── osh/           # 200+ images
    │   ├── lagman/        # 200+ images
    │   ├── manti/         # ...
    │   ├── pizza/
    │   └── ...
    └── val/
        ├── osh/
        ├── lagman/
        └── ...

Usage:
    python train.py --data_dir ./dataset --epochs 30 --batch_size 32
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

# Food classes must match the order in nutrition.json
NUTRITION_PATH = Path(__file__).parent / "data" / "nutrition.json"
with open(NUTRITION_PATH) as f:
    FOOD_CLASSES = list(json.load(f).keys())

IMG_SIZE = 224
MODEL_SAVE_PATH = Path(__file__).parent / "models" / "food_model.h5"


def build_model(num_classes: int):
    """Build EfficientNetB0 with custom classification head."""
    import tensorflow as tf
    from tensorflow.keras import layers, models

    base_model = tf.keras.applications.EfficientNetB0(
        weights="imagenet",
        include_top=False,
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
    )

    # Freeze base model initially
    base_model.trainable = False

    model = models.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.BatchNormalization(),
        layers.Dropout(0.3),
        layers.Dense(256, activation="relu"),
        layers.Dropout(0.3),
        layers.Dense(num_classes, activation="softmax"),
    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model, base_model


def train(data_dir: str, epochs: int = 30, batch_size: int = 32, fine_tune_epochs: int = 10):
    """Full training pipeline with transfer learning."""
    import tensorflow as tf

    # Data augmentation for training
    train_datagen = tf.keras.preprocessing.image.ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.15,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode="nearest",
    )

    val_datagen = tf.keras.preprocessing.image.ImageDataGenerator(rescale=1.0 / 255)

    train_gen = train_datagen.flow_from_directory(
        f"{data_dir}/train",
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=batch_size,
        class_mode="categorical",
        classes=FOOD_CLASSES,
    )

    val_gen = val_datagen.flow_from_directory(
        f"{data_dir}/val",
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=batch_size,
        class_mode="categorical",
        classes=FOOD_CLASSES,
    )

    num_classes = len(FOOD_CLASSES)
    print(f"Training with {num_classes} food classes: {FOOD_CLASSES}")

    model, base_model = build_model(num_classes)
    model.summary()

    # Phase 1: Train classification head only
    print(f"\n{'='*60}")
    print(f"Phase 1: Training classification head ({epochs} epochs)")
    print(f"{'='*60}")

    callbacks = [
        tf.keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(factor=0.5, patience=3),
    ]

    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=epochs,
        callbacks=callbacks,
    )

    # Phase 2: Fine-tune top layers of base model
    print(f"\n{'='*60}")
    print(f"Phase 2: Fine-tuning base model ({fine_tune_epochs} epochs)")
    print(f"{'='*60}")

    base_model.trainable = True
    # Freeze all layers except the last 20
    for layer in base_model.layers[:-20]:
        layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=fine_tune_epochs,
        callbacks=callbacks,
    )

    # Save model
    MODEL_SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    model.save(str(MODEL_SAVE_PATH))
    print(f"\nModel saved to {MODEL_SAVE_PATH}")
    print(f"Validation accuracy: {model.evaluate(val_gen)[1]:.2%}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train food classifier")
    parser.add_argument("--data_dir", type=str, required=True, help="Path to dataset directory")
    parser.add_argument("--epochs", type=int, default=30, help="Training epochs for phase 1")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size")
    parser.add_argument("--fine_tune_epochs", type=int, default=10, help="Fine-tuning epochs")
    args = parser.parse_args()
    train(args.data_dir, args.epochs, args.batch_size, args.fine_tune_epochs)
