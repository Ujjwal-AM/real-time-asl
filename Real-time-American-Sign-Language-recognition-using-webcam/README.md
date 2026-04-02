### Terminal 1 - Start Backend:
```bash
python -m backend.main
```
Wait for: `Application startup complete`

### Terminal 2 - Start Frontend:
```bash
streamlit run frontend/app.py
```S



# ASL Recognition System

Real-time American Sign Language recognition using webcam, FastAPI backend, and Streamlit frontend.

---

## 🚀 Quick Start (Easiest Way)

### Step 1: Install Dependencies (First Time Only)
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
OPEN_APP.bat
```

This will:
- Start backend server on http://localhost:8000
- Start frontend server on http://localhost:8501
- Open browser automatically

### Step 3: Use the Application
1. Click **"▶️ Start Camera"** button in the sidebar
2. Allow webcam access if prompted
3. Sign ASL letters in front of camera
4. Hold each letter for **1.5 seconds** to confirm
5. Watch text form in the "Formed Text" area

---

## 📋 Manual Start (Alternative)

If you prefer to start services manually:

### Terminal 1 - Start Backend:
```bash
python -m backend.main
```
Wait for: `Application startup complete`

### Terminal 2 - Start Frontend:
```bash
streamlit run frontend/app.py
```
Wait for: `You can now view your Streamlit app`

### Open Browser:
```
http://localhost:8501
```

---

## 🎯 Features

- **Real-time Recognition**: Live ASL letter detection from webcam
- **Word Formation**: Automatic word building with 1.5s confirmation
- **Special Gestures**: 
  - Sign "space" → Add space between words
  - Sign "del" → Delete last character
  - Sign "nothing" → No action
- **NLP Correction**: Auto-correct spelling mistakes
- **Text-to-Speech**: Hear your formed text spoken aloud
- **Confidence Tracking**: See prediction confidence and progress

---

## 🎮 How to Use

### Sidebar Controls:

**Backend Status**
- ✅ Connected = System ready
- ❌ Disconnected = Check if backend is running

**Camera Controls**
- ▶️ Start Camera = Begin recognition
- ⏹️ Stop Camera = Stop recognition

**Word Buffer Controls**
- 🗑️ Clear Buffer = Delete all text
- ✨ Correct Word = Auto-correct spelling
- 🔊 Speak = Text-to-speech output

### Main Display:

**Left Side**: Live camera feed with predictions

**Right Side**: 
- Current Letter (detected letter)
- Confidence (prediction accuracy %)
- Confirmation Progress (bar showing 1.5s timer)
- Formed Text (your complete text)

---

## 📁 Project Structure

```
project/
├── backend/                 # FastAPI backend server
│   ├── main.py             # API endpoints
│   ├── model_manager.py    # Model loading
│   ├── preprocessor.py     # Image preprocessing
│   ├── predictor.py        # Prediction logic
│   ├── prediction_service.py
│   ├── interfaces.py       # Abstract interfaces
│   ├── models.py           # Data models
│   ├── config.py           # Configuration
│   └── exceptions.py       # Custom exceptions
│
├── frontend/               # Streamlit frontend
│   ├── app.py             # Main application
│   ├── webcam_capture.py  # Camera handling
│   ├── api_client.py      # Backend communication
│   ├── letter_tracker.py  # Letter confirmation
│   ├── word_buffer.py     # Text management
│   ├── nlp_corrector.py   # Spelling correction
│   ├── tts_engine.py      # Text-to-speech
│   └── config.py          # Configuration
│
├── model/                  # TensorFlow model
│   └── asl_model.h5       # Trained model file
│
├── tests/                  # Unit tests
│   └── test_backend.py    # Backend tests
│
├── archive (1)/            # ASL dataset
│   ├── asl_alphabet_train/ # Training images
│   └── asl_alphabet_test/  # Test images
│
├── .streamlit/             # Streamlit config
│   └── config.toml        # Server settings
│
├── requirements.txt        # Python dependencies
├── create_dummy_model.py  # Model creation script
├── test_system.py         # System integration test
├── OPEN_APP.bat           # Quick start script
└── README.md              # This file
```

---

## 🔧 Technical Details

### Backend (FastAPI)
- **Port**: 8000
- **Endpoints**:
  - `GET /health` - Health check
  - `POST /predict` - Image prediction
- **Model**: TensorFlow CNN (64x64x3 input, 29 classes)
- **Processing**: Image normalization, resizing

### Frontend (Streamlit)
- **Port**: 8501
- **Framework**: Streamlit with OpenCV
- **Features**: Real-time webcam, API client, NLP, TTS
- **Confirmation**: 1.5 second hold time
- **Min Confidence**: 0.3 threshold

### Dependencies
- FastAPI + Uvicorn (backend server)
- Streamlit (frontend UI)
- TensorFlow (model inference)
- OpenCV (webcam capture)
- Autocorrect (NLP correction)
- pyttsx3 (text-to-speech)
- Pillow (image processing)

---

## ⚠️ Important Notes

### Current Model
The included `model/asl_model.h5` is a **DUMMY MODEL** for testing purposes. It makes random predictions.

### To Get Real Predictions:
1. Train a model using the dataset in `archive (1)/asl_alphabet_train/`
2. Save your trained model as `model/asl_model.h5`
3. Restart the application

### Model Requirements:
- Input shape: (64, 64, 3)
- Output classes: 29 (A-Z, space, del, nothing)
- Format: TensorFlow .h5 file

---

## 🐛 Troubleshooting

### Backend Won't Start
**Problem**: Port 8000 already in use  
**Solution**: Close other apps using port 8000 or change port in `backend/config.py`

### Frontend Won't Start
**Problem**: Port 8501 already in use  
**Solution**: Close other Streamlit apps or change port in `.streamlit/config.toml`

### Camera Not Working
**Problem**: Webcam access denied or in use  
**Solution**: 
- Close other apps using webcam (Zoom, Teams, etc.)
- Allow browser webcam permissions
- Check camera index in `frontend/config.py` (default: 0)

### Backend Disconnected
**Problem**: Frontend shows "❌ Disconnected"  
**Solution**:
- Ensure backend is running (`python -m backend.main`)
- Check backend URL in `frontend/config.py` (default: http://localhost:8000)
- Verify backend health: http://localhost:8000/health

### Low Prediction Accuracy
**Problem**: Wrong letters detected  
**Solution**: Replace dummy model with trained model

### Import Errors
**Problem**: Module not found errors  
**Solution**: 
```bash
pip install -r requirements.txt
```

---

## 🧪 Testing

### Run Unit Tests:
```bash
pytest tests/test_backend.py -v
```

### Run System Test:
```bash
python test_system.py
```

### Test Backend Health:
```bash
curl http://localhost:8000/health
```

### Test Prediction:
```bash
curl -X POST http://localhost:8000/predict -F "file=@test_image.jpg"
```

---

## 📊 System Requirements

- **Python**: 3.13+ (tested on 3.13.11)
- **OS**: Windows (batch files), Linux/Mac (use manual start)
- **Hardware**: Webcam required
- **RAM**: 2GB minimum (4GB recommended)
- **Storage**: 500MB for dependencies + model

---

## 🛑 Stopping the Application

### If using OPEN_APP.bat:
- Close both command prompt windows:
  - "ASL Backend" window
  - "ASL Frontend" window
- Or press `Ctrl+C` in each window

### If using manual start:
- Press `Ctrl+C` in both terminal windows

---

## 🔄 Development Workflow

### 1. Make Code Changes
Edit files in `backend/` or `frontend/`

### 2. Restart Services
Stop and restart the affected service

### 3. Test Changes
- Backend: http://localhost:8000/docs (API docs)
- Frontend: http://localhost:8501 (UI)

### 4. Run Tests
```bash
pytest tests/ -v
```

---

## 📝 Configuration Files

### Backend Config (`backend/config.py`):
```python
MODEL_PATH = "model/asl_model.h5"
HOST = "0.0.0.0"
PORT = 8000
```

### Frontend Config (`frontend/config.py`):
```python
backend_url = "http://localhost:8000"
camera_index = 0
confirmation_threshold = 1.5  # seconds
min_confidence = 0.3
```

### Streamlit Config (`.streamlit/config.toml`):
```toml
[server]
headless = true
port = 8501
```

---

## 🎓 Next Steps

1. ✅ **Test the system** with dummy model
2. 📚 **Train your model** using the dataset
3. 🔄 **Replace model file** (`model/asl_model.h5`)
4. 🚀 **Enjoy real ASL recognition!**

---

## 📄 License

See LICENSE file for details.

---

## 🤝 Support

If you encounter issues:
1. Check error messages in command prompt windows
2. Review troubleshooting section above
3. Verify all dependencies are installed
4. Ensure webcam is working and accessible

---

**Built with FastAPI, Streamlit, TensorFlow, and OpenCV**

**Version**: 1.0.0
