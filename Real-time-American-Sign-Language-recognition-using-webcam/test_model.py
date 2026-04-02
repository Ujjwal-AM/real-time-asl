"""Test the trained ASL model with test images."""
import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from PIL import Image
import matplotlib.pyplot as plt
from pathlib import Path

# Configuration
BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "model" / "asl_model.h5"
CLASS_INDICES_PATH = BASE_DIR / "model" / "class_indices.txt"
TEST_DIR = BASE_DIR / "archive(2)" / "asl_alphabet_test" / "asl_alphabet_test"
IMG_SIZE = 64

print("=" * 60)
print("ASL MODEL TESTING")
print("=" * 60)

# Load class indices
print("\nLoading class indices...")
class_labels = {}
if CLASS_INDICES_PATH.exists():
    with open(CLASS_INDICES_PATH, 'r') as f:
        for line in f:
            idx, label = line.strip().split(': ')
            class_labels[int(idx)] = label
    print(f"✓ Loaded {len(class_labels)} classes")
else:
    print("❌ Class indices file not found!")
    exit(1)

# Load model
print(f"\nLoading model from {MODEL_PATH}...")
if not MODEL_PATH.exists():
    print("❌ Model file not found! Please train the model first.")
    exit(1)

model = keras.models.load_model(str(MODEL_PATH))
print("✓ Model loaded successfully")
print(f"\nModel input shape: {model.input_shape}")
print(f"Model output shape: {model.output_shape}")

# Get test images
print(f"\nSearching for test images in {TEST_DIR}...")
test_images = list(TEST_DIR.glob("*.jpg")) + list(TEST_DIR.glob("*.png"))
print(f"✓ Found {len(test_images)} test images")

if len(test_images) == 0:
    print("❌ No test images found!")
    exit(1)

# Test on all images
print("\n" + "=" * 60)
print("TESTING MODEL")
print("=" * 60)

correct_predictions = 0
total_predictions = 0
results = []

for img_path in sorted(test_images):
    # Extract expected label from filename (e.g., "A_test.jpg" -> "A")
    filename = img_path.stem  # Get filename without extension
    if '_test' in filename:
        expected_label = filename.replace('_test', '')
    else:
        expected_label = filename
    
    # Load and preprocess image
    img = Image.open(img_path).convert('RGB')
    img_resized = img.resize((IMG_SIZE, IMG_SIZE))
    img_array = np.array(img_resized) / 255.0
    img_batch = np.expand_dims(img_array, axis=0)
    
    # Make prediction
    predictions = model.predict(img_batch, verbose=0)
    predicted_idx = np.argmax(predictions[0])
    predicted_label = class_labels[predicted_idx]
    confidence = predictions[0][predicted_idx]
    
    # Get top 3 predictions
    top_3_indices = np.argsort(predictions[0])[-3:][::-1]
    top_3_labels = [class_labels[idx] for idx in top_3_indices]
    top_3_confidences = [predictions[0][idx] for idx in top_3_indices]
    
    # Check if correct
    is_correct = (predicted_label.lower() == expected_label.lower())
    if is_correct:
        correct_predictions += 1
    total_predictions += 1
    
    # Store result
    results.append({
        'filename': img_path.name,
        'expected': expected_label,
        'predicted': predicted_label,
        'confidence': confidence,
        'correct': is_correct,
        'top_3': list(zip(top_3_labels, top_3_confidences))
    })
    
    # Print result
    status = "✓" if is_correct else "✗"
    print(f"{status} {img_path.name:20s} | Expected: {expected_label:8s} | "
          f"Predicted: {predicted_label:8s} | Confidence: {confidence*100:5.1f}%")

# Calculate accuracy
accuracy = (correct_predictions / total_predictions) * 100

print("\n" + "=" * 60)
print("TEST RESULTS")
print("=" * 60)
print(f"Total Images:        {total_predictions}")
print(f"Correct Predictions: {correct_predictions}")
print(f"Wrong Predictions:   {total_predictions - correct_predictions}")
print(f"Accuracy:            {accuracy:.2f}%")
print("=" * 60)

# Show wrong predictions
wrong_predictions = [r for r in results if not r['correct']]
if wrong_predictions:
    print(f"\n❌ Wrong Predictions ({len(wrong_predictions)}):")
    for result in wrong_predictions:
        print(f"\n  File: {result['filename']}")
        print(f"  Expected: {result['expected']}")
        print(f"  Predicted: {result['predicted']} ({result['confidence']*100:.1f}%)")
        print(f"  Top 3 predictions:")
        for label, conf in result['top_3']:
            print(f"    - {label}: {conf*100:.1f}%")

# Visualize some predictions
print("\nGenerating visualization...")
num_samples = min(12, len(test_images))
sample_indices = np.linspace(0, len(test_images)-1, num_samples, dtype=int)

fig, axes = plt.subplots(3, 4, figsize=(16, 12))
axes = axes.ravel()

for idx, img_idx in enumerate(sample_indices):
    result = results[img_idx]
    img_path = test_images[img_idx]
    
    # Load image
    img = Image.open(img_path)
    
    # Plot
    axes[idx].imshow(img)
    axes[idx].axis('off')
    
    # Title with color coding
    color = 'green' if result['correct'] else 'red'
    title = f"Expected: {result['expected']}\n"
    title += f"Predicted: {result['predicted']}\n"
    title += f"Confidence: {result['confidence']*100:.1f}%"
    axes[idx].set_title(title, color=color, fontsize=10, fontweight='bold')

plt.tight_layout()
plot_path = BASE_DIR / 'test_results.png'
plt.savefig(plot_path, dpi=150, bbox_inches='tight')
print(f"✓ Visualization saved to {plot_path}")

print("\n✓ Testing complete!")
