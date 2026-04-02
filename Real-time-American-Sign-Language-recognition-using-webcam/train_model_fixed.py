"""Train ASL Recognition Model - Fixed Version with Proper Paths."""
import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
import matplotlib.pyplot as plt
from pathlib import Path

# Configuration - Using absolute paths
BASE_DIR = Path(__file__).parent
TRAIN_DIR = BASE_DIR / "archive(2)" / "asl_alphabet_train" / "asl_alphabet_train"
TEST_DIR = BASE_DIR / "archive(2)" / "asl_alphabet_test" / "asl_alphabet_test"
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "asl_model.h5"

IMG_SIZE = 64
BATCH_SIZE = 32
EPOCHS = 30

print("=" * 60)
print("ASL RECOGNITION MODEL TRAINING - FIXED VERSION")
print("=" * 60)

# Create model directory if it doesn't exist
MODEL_DIR.mkdir(parents=True, exist_ok=True)
print(f"\n✓ Model directory created: {MODEL_DIR}")

# Verify dataset paths
print(f"\nVerifying dataset paths...")
print(f"Training directory: {TRAIN_DIR}")
print(f"Exists: {TRAIN_DIR.exists()}")

if not TRAIN_DIR.exists():
    print(f"\n❌ ERROR: Training directory not found!")
    print(f"Expected path: {TRAIN_DIR}")
    exit(1)

# Count classes
class_folders = [f for f in TRAIN_DIR.iterdir() if f.is_dir()]
print(f"\n✓ Found {len(class_folders)} classes:")
for folder in sorted(class_folders):
    image_count = len(list(folder.glob("*.jpg"))) + len(list(folder.glob("*.png")))
    print(f"  - {folder.name}: {image_count} images")

# Data augmentation for training
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=15,
    width_shift_range=0.15,
    height_shift_range=0.15,
    shear_range=0.15,
    zoom_range=0.15,
    horizontal_flip=True,
    fill_mode='nearest',
    validation_split=0.2  # 20% for validation
)

# Only rescaling for validation
val_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.2
)

print("\n" + "=" * 60)
print("LOADING DATA")
print("=" * 60)

print("\nLoading training data...")
train_generator = train_datagen.flow_from_directory(
    str(TRAIN_DIR),
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='training',
    shuffle=True
)

print("\nLoading validation data...")
val_generator = val_datagen.flow_from_directory(
    str(TRAIN_DIR),
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='validation',
    shuffle=False
)

num_classes = len(train_generator.class_indices)
print(f"\n✓ Number of classes: {num_classes}")
print(f"✓ Class labels: {sorted(train_generator.class_indices.keys())}")
print(f"✓ Training samples: {train_generator.samples}")
print(f"✓ Validation samples: {val_generator.samples}")

# Save class indices for later use
class_indices_path = MODEL_DIR / "class_indices.txt"
with open(class_indices_path, 'w') as f:
    for label, idx in sorted(train_generator.class_indices.items(), key=lambda x: x[1]):
        f.write(f"{idx}: {label}\n")
print(f"✓ Class indices saved to: {class_indices_path}")

# Build improved CNN model
print("\n" + "=" * 60)
print("BUILDING MODEL")
print("=" * 60)

model = keras.Sequential([
    # First Convolutional Block
    layers.Conv2D(32, (3, 3), activation='relu', padding='same', 
                  input_shape=(IMG_SIZE, IMG_SIZE, 3)),
    layers.BatchNormalization(),
    layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    # Second Convolutional Block
    layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    # Third Convolutional Block
    layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    # Fourth Convolutional Block
    layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    # Flatten and Dense Layers
    layers.Flatten(),
    layers.Dense(512, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.5),
    layers.Dense(256, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.5),
    layers.Dense(num_classes, activation='softmax')
])

# Compile model with optimized settings
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=3, name='top_3_accuracy')]
)

print("\n✓ Model Summary:")
model.summary()

# Callbacks
callbacks = [
    ModelCheckpoint(
        str(MODEL_PATH),
        monitor='val_accuracy',
        save_best_only=True,
        mode='max',
        verbose=1
    ),
    EarlyStopping(
        monitor='val_loss',
        patience=7,
        restore_best_weights=True,
        verbose=1
    ),
    ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=3,
        min_lr=0.00001,
        verbose=1
    )
]

# Train model
print("\n" + "=" * 60)
print("STARTING TRAINING")
print("=" * 60)
print(f"Epochs: {EPOCHS}")
print(f"Batch Size: {BATCH_SIZE}")
print(f"Image Size: {IMG_SIZE}x{IMG_SIZE}")
print("=" * 60 + "\n")

history = model.fit(
    train_generator,
    epochs=EPOCHS,
    validation_data=val_generator,
    callbacks=callbacks,
    verbose=1
)

# Save final model
model.save(str(MODEL_PATH))
print(f"\n✓ Model saved to {MODEL_PATH}")

# Plot training history
print("\nGenerating training plots...")
plt.figure(figsize=(15, 5))

# Accuracy plot
plt.subplot(1, 3, 1)
plt.plot(history.history['accuracy'], label='Training Accuracy', linewidth=2)
plt.plot(history.history['val_accuracy'], label='Validation Accuracy', linewidth=2)
plt.title('Model Accuracy', fontsize=14, fontweight='bold')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.legend()
plt.grid(True, alpha=0.3)

# Loss plot
plt.subplot(1, 3, 2)
plt.plot(history.history['loss'], label='Training Loss', linewidth=2)
plt.plot(history.history['val_loss'], label='Validation Loss', linewidth=2)
plt.title('Model Loss', fontsize=14, fontweight='bold')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.legend()
plt.grid(True, alpha=0.3)

# Top-3 Accuracy plot
plt.subplot(1, 3, 3)
plt.plot(history.history['top_3_accuracy'], label='Training Top-3', linewidth=2)
plt.plot(history.history['val_top_3_accuracy'], label='Validation Top-3', linewidth=2)
plt.title('Top-3 Accuracy', fontsize=14, fontweight='bold')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.legend()
plt.grid(True, alpha=0.3)

plt.tight_layout()
plot_path = BASE_DIR / 'training_history.png'
plt.savefig(plot_path, dpi=150)
print(f"✓ Training plots saved to {plot_path}")

# Final results
final_train_acc = history.history['accuracy'][-1]
final_val_acc = history.history['val_accuracy'][-1]
best_val_acc = max(history.history['val_accuracy'])
final_train_loss = history.history['loss'][-1]
final_val_loss = history.history['val_loss'][-1]

print("\n" + "=" * 60)
print("TRAINING COMPLETE")
print("=" * 60)
print(f"Final Training Accuracy:   {final_train_acc*100:.2f}%")
print(f"Final Validation Accuracy: {final_val_acc*100:.2f}%")
print(f"Best Validation Accuracy:  {best_val_acc*100:.2f}%")
print(f"Final Training Loss:       {final_train_loss:.4f}")
print(f"Final Validation Loss:     {final_val_loss:.4f}")
print("\n✓ Model file: " + str(MODEL_PATH))
print("✓ Class indices: " + str(class_indices_path))
print("✓ Training plots: " + str(plot_path))
print("\nNext steps:")
print("1. Test the model: python test_model.py")
print("2. Start backend: python -m backend.main")
print("3. Start frontend: streamlit run frontend/app.py")
print("=" * 60)
