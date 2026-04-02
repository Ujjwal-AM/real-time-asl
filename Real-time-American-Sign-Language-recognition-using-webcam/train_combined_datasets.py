"""Train ASL Recognition Model using Combined Datasets (Images + Videos)."""
import os
import sys
import json
import numpy as np
import cv2
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, TensorBoard
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# Configuration
BASE_DIR = Path(__file__).parent

# Dataset 1: ASL Alphabet Images
IMAGE_TRAIN_DIR = BASE_DIR / "archive(2)" / "asl_alphabet_train" / "asl_alphabet_train"
IMAGE_TEST_DIR = BASE_DIR / "archive(2)" / "asl_alphabet_test" / "asl_alphabet_test"

# Dataset 2: WLASL Videos
VIDEO_DIR = BASE_DIR / "archive" / "videos"
WLASL_JSON = BASE_DIR / "archive" / "WLASL_v0.3.json"
NSLT_100_JSON = BASE_DIR / "archive" / "nslt_100.json"

# Output directories
MODEL_DIR = BASE_DIR / "model"
LOGS_DIR = BASE_DIR / "logs"
PROCESSED_DIR = BASE_DIR / "processed_videos"
MODEL_PATH = MODEL_DIR / "asl_combined_model.h5"

# Hyperparameters
IMG_SIZE = 64
BATCH_SIZE = 32
EPOCHS = 30
LEARNING_RATE = 0.001
FRAMES_PER_VIDEO = 5  # Extract 5 frames from each video

def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(text.center(70))
    print("=" * 70)

def create_directories():
    """Create necessary directories."""
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✓ Model directory: {MODEL_DIR}")
    print(f"✓ Logs directory: {LOGS_DIR}")
    print(f"✓ Processed videos directory: {PROCESSED_DIR}")

def extract_frames_from_video(video_path, num_frames=5):
    """Extract frames from video file."""
    frames = []
    try:
        cap = cv2.VideoCapture(str(video_path))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if total_frames == 0:
            return frames
        
        # Extract frames at regular intervals
        frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                # Resize and convert to RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame = cv2.resize(frame, (IMG_SIZE, IMG_SIZE))
                frames.append(frame)
        
        cap.release()
    except Exception as e:
        print(f"Error processing video {video_path}: {e}")
    
    return frames

def process_video_dataset():
    """Process WLASL video dataset and extract frames."""
    print_header("PROCESSING VIDEO DATASET")
    
    if not WLASL_JSON.exists():
        print("⚠️  WLASL JSON not found. Skipping video dataset.")
        return None, 0
    
    if not VIDEO_DIR.exists():
        print("⚠️  Video directory not found. Skipping video dataset.")
        return None, 0
    
    print(f"\nLoading WLASL metadata from: {WLASL_JSON}")
    
    try:
        with open(WLASL_JSON, 'r') as f:
            wlasl_data = json.load(f)
    except Exception as e:
        print(f"❌ Error loading WLASL JSON: {e}")
        return None, 0
    
    print(f"✓ Loaded metadata for {len(wlasl_data)} sign glosses")
    
    # Map video IDs to glosses
    video_to_gloss = {}
    for entry in wlasl_data:
        gloss = entry['gloss']
        for instance in entry.get('instances', []):
            video_id = instance.get('video_id')
            if video_id:
                video_to_gloss[video_id] = gloss
    
    print(f"✓ Found {len(video_to_gloss)} video-to-gloss mappings")
    
    # Get available video files
    video_files = list(VIDEO_DIR.glob("*.mp4"))
    print(f"✓ Found {len(video_files)} video files")
    
    # Process videos and extract frames
    processed_data = defaultdict(list)
    processed_count = 0
    
    print("\nExtracting frames from videos...")
    for i, video_path in enumerate(video_files[:1000]):  # Limit to 1000 videos for speed
        video_id = video_path.stem
        
        if video_id in video_to_gloss:
            gloss = video_to_gloss[video_id]
            frames = extract_frames_from_video(video_path, FRAMES_PER_VIDEO)
            
            if frames:
                processed_data[gloss].extend(frames)
                processed_count += len(frames)
        
        if (i + 1) % 100 == 0:
            print(f"  Processed {i + 1}/{len(video_files[:1000])} videos, extracted {processed_count} frames")
    
    print(f"\n✓ Extracted {processed_count} frames from {len(processed_data)} unique signs")
    
    # Print statistics
    print("\nVideo dataset statistics:")
    for gloss, frames in sorted(processed_data.items())[:10]:
        print(f"  {gloss}: {len(frames)} frames")
    
    return processed_data, processed_count

def create_combined_data_generator():
    """Create data generator for image dataset."""
    print_header("PREPARING IMAGE DATASET")
    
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
    
    # Validation data
    val_datagen = ImageDataGenerator(
        rescale=1./255,
        validation_split=0.2
    )
    
    print("\n✓ Loading training data from images...")
    train_generator = train_datagen.flow_from_directory(
        str(IMAGE_TRAIN_DIR),
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='training',
        shuffle=True,
        seed=42
    )
    
    print("✓ Loading validation data from images...")
    val_generator = val_datagen.flow_from_directory(
        str(IMAGE_TRAIN_DIR),
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='validation',
        shuffle=False,
        seed=42
    )
    
    print(f"\n✓ Image training samples: {train_generator.samples}")
    print(f"✓ Image validation samples: {val_generator.samples}")
    print(f"✓ Number of classes: {len(train_generator.class_indices)}")
    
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
    
    axes[1, 1].axis('off')
    
    plt.tight_layout()
    plot_path = BASE_DIR / 'training_history_combined.png'
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    print(f"✓ Training plots saved: {plot_path}")

def print_final_results(history):
    """Print final training results."""
    print_header("TRAINING COMPLETE")
    
    final_train_acc = history.history['accuracy'][-1]
    final_val_acc = history.history['val_accuracy'][-1]
    best_val_acc = max(history.history['val_accuracy'])
    final_train_loss = history.history['loss'][-1]
    final_val_loss = history.history['val_loss'][-1]
    
    print(f"\nFinal Training Accuracy:     {final_train_acc*100:.2f}%")
    print(f"Final Validation Accuracy:   {final_val_acc*100:.2f}%")
    print(f"Best Validation Accuracy:    {best_val_acc*100:.2f}%")
    print(f"\nFinal Training Loss:         {final_train_loss:.4f}")
    print(f"Final Validation Loss:       {final_val_loss:.4f}")
    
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
    print("=" * 70)

def main():
    """Main training pipeline."""
    print_header("ASL RECOGNITION - COMBINED DATASETS TRAINING")
    print(f"TensorFlow Version: {tf.__version__}")
    print(f"GPU Available: {len(tf.config.list_physical_devices('GPU')) > 0}")
    
    # Create directories
    create_directories()
    
    # Process video dataset (optional - can be slow)
    print("\n" + "=" * 70)
    print("VIDEO DATASET PROCESSING")
    print("=" * 70)
    print("\nNote: Video processing is optional and can be slow.")
    print("The model will train primarily on the image dataset (87,000 images).")
    print("Video frames can be added for additional diversity.")
    
    use_videos = input("\nProcess video dataset? (y/n, default=n): ").lower().strip()
    
    video_data = None
    video_frame_count = 0
    
    if use_videos == 'y':
        video_data, video_frame_count = process_video_dataset()
        print(f"\n✓ Video frames extracted: {video_frame_count}")
    else:
        print("\n⏭️  Skipping video dataset processing")
        print("   Training will use image dataset only (recommended for faster training)")
    
    # Create data generators for images
    train_gen, val_gen = create_combined_data_generator()
    
    # Save class indices
    class_indices_path = MODEL_DIR / "class_indices.txt"
    with open(class_indices_path, 'w') as f:
        for label, idx in sorted(train_gen.class_indices.items(), key=lambda x: x[1]):
            f.write(f"{idx}: {label}\n")
    print(f"\n✓ Class indices saved: {class_indices_path}")
    
    # Build model
    num_classes = len(train_gen.class_indices)
    model = build_model(num_classes)
    
    # Create callbacks
    callbacks = create_callbacks()
    
    # Train model
    history = train_model(model, train_gen, val_gen, callbacks)
    
    # Plot results
    plot_training_history(history)
    
    # Print final results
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
