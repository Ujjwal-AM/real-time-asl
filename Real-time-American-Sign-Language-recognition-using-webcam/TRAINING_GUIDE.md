# ASL Recognition - Complete Training Guide

## 📁 Dataset Structure

Your project has two datasets:

### Dataset 1: ASL Alphabet (Image Classification)
```
archive (1)/
├── asl_alphabet_train/
│   └── asl_alphabet_train/
│       ├── A/ (3000 images)
│       ├── B/ (3000 images)
│       ├── C/ (3000 images)
│       ... (26 letters)
│       ├── space/ (3000 images)
│       ├── del/ (3000 images)
│       └── nothing/ (3000 images)
└── asl_alphabet_test/
    └── asl_alphabet_test/
        ├── A_test.jpg
        ├── B_test.jpg
        ... (29 test images)
```

### Dataset 2: WLASL Video Dataset
```
archive/
├── videos/ (11,980 video files)
├── WLASL_v0.3.json
├── nslt_100.json
├── nslt_300.json
├── nslt_1000.json
└── nslt_2000.json
```

## 🚀 Quick Start Training

### Step 1: Verify Setup
```bash
python setup_and_verify.py
```

This will:
- Check Python version
- Verify dataset paths
- Count training images
- Check dependencies
- Create necessary directories

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

Or with conda:
```bash
conda activate myenv
pip install -r requirements.txt
```

### Step 3: Train the Model
```bash
python train_complete.py
```

This will:
- Load and augment training data
- Build CNN model
- Train for 30 epochs
- Save best model to `model/asl_model.h5`
- Generate training plots

**Expected Training Time:**
- CPU: 2-4 hours
- GPU: 20-40 minutes

### Step 4: Test the Model
```bash
python test_model.py
```

This will:
- Load trained model
- Test on 29 test images
- Show accuracy and predictions
- Generate visualization

### Step 5: Run the Application
```bash
# Terminal 1 - Backend
python -m backend.main

# Terminal 2 - Frontend
streamlit run frontend/app.py
```

## 📊 Training Configuration

### Current Settings (train_complete.py)
```python
IMG_SIZE = 64          # Image size (64x64)
BATCH_SIZE = 32        # Batch size
EPOCHS = 30            # Training epochs
LEARNING_RATE = 0.001  # Initial learning rate
```

### Data Augmentation
- Rotation: ±20°
- Width/Height shift: ±20%
- Shear: ±20%
- Zoom: ±20%
- Horizontal flip: Yes
- Brightness: 80-120%

### Model Architecture
```
Input: 64x64x3 RGB images

Block 1: Conv2D(32) → BatchNorm → Conv2D(32) → BatchNorm → MaxPool → Dropout(0.25)
Block 2: Conv2D(64) → BatchNorm → Conv2D(64) → BatchNorm → MaxPool → Dropout(0.25)
Block 3: Conv2D(128) → BatchNorm → Conv2D(128) → BatchNorm → MaxPool → Dropout(0.25)
Block 4: Conv2D(256) → BatchNorm → Conv2D(256) → BatchNorm → MaxPool → Dropout(0.25)

Dense: Flatten → Dense(512) → BatchNorm → Dropout(0.5)
       → Dense(256) → BatchNorm → Dropout(0.5)
       → Dense(29, softmax)

Output: 29 classes (A-Z, space, del, nothing)
```

## 🎯 Expected Results

### Training Metrics
- Training Accuracy: 95-99%
- Validation Accuracy: 90-95%
- Training Loss: 0.05-0.15
- Validation Loss: 0.15-0.30

### Test Accuracy
- Expected: 85-95% on test images
- Note: Test images are single samples per class

## 📝 Training Scripts Comparison

### 1. `train_model.py` (Original)
- Basic training script
- Uses relative paths
- 20 epochs
- May have path issues

### 2. `train_model_fixed.py` (Fixed Paths)
- Fixed dataset paths using Path
- Creates model directory
- Saves class indices
- Better error handling

### 3. `train_complete.py` (Recommended)
- Complete training pipeline
- Comprehensive verification
- Better data augmentation
- TensorBoard logging
- Detailed progress reporting
- Best for production use

## 🔧 Troubleshooting

### Issue: "Training directory not found"
**Solution:**
```bash
# Verify paths
python setup_and_verify.py

# Check if dataset exists
ls "archive (1)/asl_alphabet_train/asl_alphabet_train"
```

### Issue: "No training images found"
**Cause:** Dataset folders are empty

**Solution:**
1. Check if images are in correct folders
2. Verify image formats (.jpg or .png)
3. Re-extract dataset if needed

### Issue: "Out of memory"
**Solution:**
Reduce batch size in training script:
```python
BATCH_SIZE = 16  # or 8
```

### Issue: "Model accuracy is low"
**Solutions:**
1. Train for more epochs (increase EPOCHS)
2. Adjust learning rate
3. Check data augmentation
4. Verify dataset quality

### Issue: "Training is too slow"
**Solutions:**
1. Use GPU if available
2. Reduce image size (IMG_SIZE = 32)
3. Reduce batch size
4. Use fewer epochs for testing

## 📈 Monitoring Training

### Real-time Monitoring
Watch the terminal output for:
- Epoch progress
- Training/validation accuracy
- Training/validation loss
- Learning rate changes
- Early stopping triggers

### TensorBoard (Optional)
```bash
tensorboard --logdir=logs
```
Then open: http://localhost:6006

### Training Plots
After training, check:
- `training_history.png` - Accuracy and loss curves
- `test_results.png` - Test predictions visualization

## 🎓 Advanced Training

### Fine-tuning Hyperparameters

Edit `train_complete.py`:

```python
# For better accuracy (slower)
EPOCHS = 50
BATCH_SIZE = 16
LEARNING_RATE = 0.0005

# For faster training (lower accuracy)
EPOCHS = 15
BATCH_SIZE = 64
LEARNING_RATE = 0.002

# For small GPU memory
BATCH_SIZE = 8
IMG_SIZE = 32
```

### Transfer Learning (Future Enhancement)
Use pre-trained models like MobileNet or ResNet:
```python
base_model = keras.applications.MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights='imagenet'
)
```

## 📦 Output Files

After training, you'll have:

```
model/
├── asl_model.h5           # Trained model (50-100 MB)
└── class_indices.txt      # Class label mapping

logs/
└── 20240331_120000/       # TensorBoard logs

training_history.png       # Training curves
test_results.png          # Test predictions
QUICK_START.txt           # Quick reference
```

## 🔄 Retraining

To retrain from scratch:
```bash
# Remove old model
rm model/asl_model.h5

# Train again
python train_complete.py
```

To continue training (fine-tune):
```python
# In train_complete.py, add:
model = keras.models.load_model('model/asl_model.h5')
# Then continue training
```

## 📊 Dataset Statistics

### ASL Alphabet Dataset
- Total classes: 29
- Images per class: ~3,000
- Total training images: ~87,000
- Image size: 200x200 (resized to 64x64)
- Format: RGB JPG
- Background: Various

### Class Distribution
All classes are balanced with equal samples.

## 🎯 Next Steps After Training

1. ✅ Verify model accuracy (>85%)
2. ✅ Test with test images
3. ✅ Start backend server
4. ✅ Start frontend application
5. ✅ Test with real-time webcam
6. ✅ Fine-tune if needed

## 📞 Support

If training fails:
1. Check `setup_and_verify.py` output
2. Verify all dependencies installed
3. Check dataset paths
4. Review error messages
5. Try with smaller BATCH_SIZE

## 🎉 Success Indicators

Training is successful when:
- ✅ No errors during training
- ✅ Validation accuracy > 85%
- ✅ Model file created (~50-100 MB)
- ✅ Test accuracy > 80%
- ✅ Backend loads model successfully
- ✅ Real-time predictions work

---

**Ready to train? Run:**
```bash
python train_complete.py
```

Good luck! 🚀
