"""Streamlit frontend application for ASL Recognition."""
import logging
import streamlit as st
import time
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from frontend.config import settings
from frontend.webcam_capture import WebcamCapture
from frontend.api_client import APIClient
from frontend.letter_tracker import LetterConfirmationTracker
from frontend.word_buffer import WordBuffer
from frontend.nlp_corrector import NLPCorrector
from frontend.tts_engine import TTSEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="ASL Recognition",
    page_icon="🤟",
    layout="wide"
)

# Initialize session state
if 'word_buffer' not in st.session_state:
    st.session_state.word_buffer = WordBuffer()

if 'letter_tracker' not in st.session_state:
    st.session_state.letter_tracker = LetterConfirmationTracker(
        confirmation_threshold=settings.confirmation_threshold,
        min_confidence=settings.min_confidence
    )

if 'api_client' not in st.session_state:
    st.session_state.api_client = APIClient(settings.backend_url)

if 'nlp_corrector' not in st.session_state:
    st.session_state.nlp_corrector = NLPCorrector()

if 'tts_engine' not in st.session_state:
    st.session_state.tts_engine = TTSEngine()

if 'webcam' not in st.session_state:
    st.session_state.webcam = None

if 'is_running' not in st.session_state:
    st.session_state.is_running = False

if 'current_prediction' not in st.session_state:
    st.session_state.current_prediction = None

if 'current_confidence' not in st.session_state:
    st.session_state.current_confidence = 0.0

# Title and description
st.title("🤟 Real-Time ASL Recognition")
st.markdown("Communicate using American Sign Language with real-time translation")

# Sidebar for controls
with st.sidebar:
    st.header("Controls")
    
    # Backend status
    st.subheader("Backend Status")
    if st.session_state.api_client.health_check():
        st.success("✅ Connected")
    else:
        st.error("❌ Disconnected")
        st.warning("Please ensure the backend is running")
    
    st.divider()
    
    # Camera controls
    st.subheader("Camera")
    
    if not st.session_state.is_running:
        if st.button("▶️ Start Camera", width='stretch'):
            webcam = WebcamCapture(settings.camera_index)
            if webcam.start():
                st.session_state.webcam = webcam
                st.session_state.is_running = True
                st.rerun()
            else:
                st.error("Failed to start webcam")
    else:
        if st.button("⏹️ Stop Camera", width='stretch'):
            if st.session_state.webcam:
                st.session_state.webcam.stop()
            st.session_state.is_running = False
            st.session_state.webcam = None
            st.rerun()
    
    st.divider()
    
    # Word buffer controls
    st.subheader("Word Buffer")
    
    if st.button("🗑️ Clear Buffer", width='stretch'):
        st.session_state.word_buffer.clear()
        st.rerun()
    
    if st.button("✨ Correct Word", width='stretch'):
        current_text = st.session_state.word_buffer.get_text()
        if current_text:
            result = st.session_state.nlp_corrector.correct_text(current_text)
            if result.has_changes:
                st.session_state.word_buffer.set_text(result.corrected_text)
                st.success(f"Corrected {len(result.changes)} word(s)")
                for original, corrected in result.changes:
                    st.info(f"{original} → {corrected}")
                st.rerun()
            else:
                st.info("No corrections needed")
        else:
            st.warning("Buffer is empty")
    
    if st.button("🔊 Speak", width='stretch'):
        current_text = st.session_state.word_buffer.get_text()
        if current_text:
            with st.spinner("Speaking..."):
                success = st.session_state.tts_engine.speak(current_text)
                if success:
                    st.success("Speech completed")
                else:
                    st.error("Speech failed")
        else:
            st.warning("Buffer is empty")
    
    st.divider()
    
    # Settings
    st.subheader("Settings")
    st.info(f"Confirmation Time: {settings.confirmation_threshold}s")
    st.info(f"Min Confidence: {settings.min_confidence}")

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📹 Live Camera Feed")
    video_placeholder = st.empty()
    
    if st.session_state.is_running and st.session_state.webcam:
        # Capture and display frame
        frame = st.session_state.webcam.capture_frame()
        
        if frame is not None:
            # Display frame
            video_placeholder.image(frame, channels="RGB", width='stretch')
            
            # Send frame to backend for prediction
            prediction_result = st.session_state.api_client.predict(frame)
            
            if prediction_result:
                predicted_letter = prediction_result['predicted_letter']
                confidence = prediction_result['confidence']
                
                st.session_state.current_prediction = predicted_letter
                st.session_state.current_confidence = confidence
                
                # Update letter tracker
                confirmed_letter = st.session_state.letter_tracker.update(
                    predicted_letter,
                    confidence
                )
                
                # Handle confirmed letter
                if confirmed_letter:
                    if confirmed_letter == 'space':
                        st.session_state.word_buffer.add_space()
                    elif confirmed_letter == 'del':
                        st.session_state.word_buffer.delete_last()
                    elif confirmed_letter != 'nothing':
                        st.session_state.word_buffer.add_letter(confirmed_letter)
        else:
            video_placeholder.warning("Failed to capture frame")
        
        # Auto-refresh
        time.sleep(0.1)
        st.rerun()
    else:
        video_placeholder.info("Click 'Start Camera' to begin")

with col2:
    st.subheader("📊 Prediction Info")
    
    # Current prediction
    if st.session_state.current_prediction:
        st.metric(
            "Current Letter",
            st.session_state.current_prediction,
            delta=None
        )
        
        st.metric(
            "Confidence",
            f"{st.session_state.current_confidence * 100:.1f}%",
            delta=None
        )
        
        # Confirmation progress
        if st.session_state.is_running:
            progress = st.session_state.letter_tracker.get_progress()
            st.progress(progress, text="Confirmation Progress")
    else:
        st.info("No prediction yet")
    
    st.divider()
    
    # Word buffer display
    st.subheader("📝 Formed Text")
    current_text = st.session_state.word_buffer.get_text()
    
    if current_text:
        st.text_area(
            "Buffer",
            value=current_text,
            height=200,
            disabled=True,
            label_visibility="collapsed"
        )
        st.caption(f"Characters: {len(current_text)}/500")
    else:
        st.info("Start signing to form text")

# Footer
st.divider()
st.caption("ASL Recognition System v1.0.0 | Built with FastAPI & Streamlit")
