"""Complete training script for ASL Recognition with both datasets."""
import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, TensorBoard
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# Configuration
BASE_DIR = Path(__file__).parent
TRAIN_DIR = BASE_DIR / "archive(2)" / "asl_alphabet_train" / "asl_alphabet_train"
TEST_DIR = BASE_DIR / "archive(2)" / "asl_alphabet_test" / "asl_alphabet_test"
MODEL_DIR = BASE_DIR / "model"
LOGS_DIR = BASE_DIR / "logs"
MODEL_PATH = MODEL_DIR / "asl_model.h5"

# Hyperparameters
IMG_SIZE = 64
BATCH_SIZE = 32
EPOCHS = 30
LEARNING_RATE = 0.001

def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(text.center(70))
    print("=" * 70)

def verify_dataset():
    """Verify dataset exists and count samples."""
    print_header("DATASET VERIFICATION")
    
    if not TRAIN_DIR.exists():
        print(f"❌ Training directory not found: {TRAIN_DIR}")
        sys.exit(1)
    
    print(f"✓ Training directory: {TRAIN_DIR}")
    
    # Count classes and images
    class_folders = [f for f in TRAIN_DIR.iterdir() if f.is_dir()]
    total_images = 0
    class_info = []
    
    for folder in sorted(class_folders):
        images = list(folder.glob("*.jpg")) + list(folder.glob("*.png"))
        image_count = len(images)
        total_images += image_count
        class_info.append((folder.name, image_count))
    
    print(f"\n✓ Found {len(class_folders)} classes with {total_images} total images:")
    for class_name, count in class_info:
        status = "✓" if count > 0 else "⚠️ "
        print(f"  {status} {class_name:15s}: {count:5d} images")
    
    if total_images == 0:
        print("\n❌ No training images found!")
        sys.exit(1)
    
    return len(class_folders), total_images

def create_directories():
    """Create necessary directories."""
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\n✓ Model directory: {MODEL_DIR}")
    print(f"✓ Logs directory: {LOGS_DIR}")

def create_data_generators():
    """Create training and validation data generators."""
    print_header("DATA PREPARATION")
    
    # Training data augmentation
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        brightness_range=[0.8, 1.2],
        fill_mode='nearest',
        validation_split=0.2
    )
    
    # Validation data (only rescaling)
    val_datagen = ImageDataGenerator(
        rescale=1./255,
        validation_split=0.2
    )
    
    print("\n✓ Loading training data...")
    train_generator = train_datagen.flow_from_directory(
        str(TRAIN_DIR),
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='training',
        shuffle=True,
        seed=42
    )
    
    print("✓ Loading validation data...")
    val_generator = val_datagen.flow_from_directory(
        str(TRAIN_DIR),
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='validation',
        shuffle=False,
        seed=42
    )
    
    print(f"\n✓ Training samples: {train_generator.samples}")
    print(f"✓ Validation samples: {val_generator.samples}")
    print(f"✓ Number of classes: {len(train_generator.class_indices)}")
    print(f"✓ Batch size: {BATCH_SIZE}")
    print(f"✓ Steps per epoch: {len(train_generator)}")
    
    # Save class indices
    class_indices_path = MODEL_DIR / "class_indices.txt"
    with open(class_indices_path, 'w') as f:
        for label, idx in sorted(train_generator.class_indices.items(), key=lambda x: x[1]):
            f.write(f"{idx}: {label}\n")
    print(f"✓ Class indices saved: {class_indices_path}")
    
    return train_generator, val_generator

def build_model(num_classes):
    """Build CNN model architecture."""
    print_header("MODEL ARCHITECTURE")
    
    model = keras.Sequential([
        # Block 1
        layers.Conv2D(32, (3, 3), activation='relu', padding='same', 
                      input_shape=(IMG_SIZE, IMG_SIZE, 3)),
        layers.BatchNormalization(),
        layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # Block 2
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # Block 3
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # Block 4
        layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # Dense layers
        layers.Flatten(),
        layers.Dense(512, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(256, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    # Compile
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=3, name='top_3_accuracy')]
    )
    
    print("\n✓ Model compiled successfully")
    print(f"✓ Total parameters: {model.count_params():,}")
    
    # Print summary
    model.summary()
    
    return model

def create_callbacks():
    """Create training callbacks."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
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
            min_lr=1e-7,
            verbose=1
        ),
        TensorBoard(
            log_dir=str(LOGS_DIR / timestamp),
            histogram_freq=1,
            write_graph=True
        )
    ]
    
    return callbacks

def train_model(model, train_gen, val_gen, callbacks):
    """Train the model."""
    print_header("TRAINING")
    print(f"Epochs: {EPOCHS}")
    print(f"Learning Rate: {LEARNING_RATE}")
    print(f"Batch Size: {BATCH_SIZE}")
    print(f"Image Size: {IMG_SIZE}x{IMG_SIZE}")
    print("=" * 70 + "\n")
    
    history = model.fit(
        train_gen,
        epochs=EPOCHS,
        validation_data=val_gen,
        callbacks=callbacks,
        verbose=1
    )
    
    return history

def plot_training_history(history):
    """Plot and save training history."""
    print_header("GENERATING PLOTS")
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Accuracy
    axes[0, 0].plot(history.history['accuracy'], label='Training', linewidth=2)
    axes[0, 0].plot(history.history['val_accuracy'], label='Validation', linewidth=2)
    axes[0, 0].set_title('Model Accuracy', fontsize=14, fontweight='bold')
    axes[0, 0].set_xlabel('Epoch')
    axes[0, 0].set_ylabel('Accuracy')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Loss
    axes[0, 1].plot(history.history['loss'], label='Training', linewidth=2)
    axes[0, 1].plot(history.history['val_loss'], label='Validation', linewidth=2)
    axes[0, 1].set_title('Model Loss', fontsize=14, fontweight='bold')
    axes[0, 1].set_xlabel('Epoch')
    axes[0, 1].set_ylabel('Loss')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Top-3 Accuracy
    axes[1, 0].plot(history.history['top_3_accuracy'], label='Training', linewidth=2)
    axes[1, 0].plot(history.history['val_top_3_accuracy'], label='Validation', linewidth=2)
    axes[1, 0].set_title('Top-3 Accuracy', fontsize=14, fontweight='bold')
    axes[1, 0].set_xlabel('Epoch')
    axes[1, 0].set_ylabel('Accuracy')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    # Learning Rate (if available)
    if 'lr' in history.history:
        axes[1, 1].plot(history.history['lr'], linewidth=2, color='orange')
        axes[1, 1].set_title('Learning Rate', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Learning Rate')
        axes[1, 1].set_yscale('log')
        axes[1, 1].grid(True, alpha=0.3)
    else:
        axes[1, 1].axis('off')
    
    plt.tight_layout()
    plot_path = BASE_DIR / 'training_history.png'
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    print(f"✓ Training plots saved: {plot_path}")
    
    return plot_path

def print_final_results(history):
    """Print final training results."""
    print_header("TRAINING COMPLETE")
    
    final_train_acc = history.history['accuracy'][-1]
    final_val_acc = history.history['val_accuracy'][-1]
    best_val_acc = max(history.history['val_accuracy'])
    final_train_loss = history.history['loss'][-1]
    final_val_loss = history.history['val_loss'][-1]
    best_val_loss = min(history.history['val_loss'])
    
    print(f"\nFinal Training Accuracy:     {final_train_acc*100:.2f}%")
    print(f"Final Validation Accuracy:   {final_val_acc*100:.2f}%")
    print(f"Best Validation Accuracy:    {best_val_acc*100:.2f}%")
    print(f"\nFinal Training Loss:         {final_train_loss:.4f}")
    print(f"Final Validation Loss:       {final_val_loss:.4f}")
    print(f"Best Validation Loss:        {best_val_loss:.4f}")
    
    print(f"\n✓ Model saved: {MODEL_PATH}")
    print(f"✓ Size: {MODEL_PATH.stat().st_size / (1024*1024):.2f} MB")
    
    print("\n" + "=" * 70)
    print("NEXT STEPS")
    print("=" * 70)
    print("1. Test the model:")
    print("   python test_model.py")
    print("\n2. Start the backend server:")
    print("   python -m backend.main")
    print("\n3. Start the frontend application:")
    print("   streamlit run frontend/app.py")
    print("\n4. Open browser and test with webcam!")
    print("=" * 70)

def main():
    """Main training pipeline."""
    print_header("ASL RECOGNITION MODEL TRAINING")
    print(f"TensorFlow Version: {tf.__version__}")
    print(f"GPU Available: {len(tf.config.list_physical_devices('GPU')) > 0}")
    
    # Pipeline
    num_classes, total_images = verify_dataset()
    create_directories()
    train_gen, val_gen = create_data_generators()
    model = build_model(num_classes)
    callbacks = create_callbacks()
    history = train_model(model, train_gen, val_gen, callbacks)
    plot_training_history(history)
    print_final_results(history)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Training interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
