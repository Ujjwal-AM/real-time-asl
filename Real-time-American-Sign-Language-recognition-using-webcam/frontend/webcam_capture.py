"""Webcam capture component."""
import logging
from typing import Optional
import cv2
import numpy as np


class WebcamCapture:
    """Handles webcam initialization and frame capture (Single Responsibility Principle)."""
    
    def __init__(self, camera_index: int = 0):
        """
        Initialize webcam capture.
        
        Args:
            camera_index: Camera device index (default: 0)
        """
        self.camera_index = camera_index
        self.cap: Optional[cv2.VideoCapture] = None
        self.is_active = False
        self.logger = logging.getLogger(__name__)
    
    def start(self) -> bool:
        """
        Initialize webcam connection.
        
        Returns:
            True if webcam started successfully, False otherwise
        """
        try:
            # Try DirectShow backend first (better for Windows)
            self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
            
            if not self.cap.isOpened():
                self.logger.warning(f"DirectShow failed, trying default backend")
                # Fallback to default backend
                self.cap = cv2.VideoCapture(self.camera_index)
            
            if not self.cap.isOpened():
                self.logger.error(f"Failed to open camera {self.camera_index}")
                return False
            
            # Set camera properties for better performance
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer to get latest frames
            
            # Test capture to ensure camera is working
            ret, test_frame = self.cap.read()
            if not ret or test_frame is None:
                self.logger.error("Camera opened but cannot read frames")
                self.cap.release()
                return False
            
            self.is_active = True
            self.logger.info(f"Webcam {self.camera_index} started successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error starting webcam: {str(e)}")
            if self.cap is not None:
                self.cap.release()
            return False
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        Capture single frame from webcam.
        
        Returns:
            Numpy array containing the frame, or None if capture fails
        """
        if not self.is_active or self.cap is None:
            self.logger.warning("Webcam not active")
            return None
        
        try:
            ret, frame = self.cap.read()
            
            if not ret:
                self.logger.warning("Failed to capture frame")
                return None
            
            # Convert BGR to RGB (OpenCV uses BGR by default)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            return frame_rgb
            
        except Exception as e:
            self.logger.error(f"Error capturing frame: {str(e)}")
            return None
    
    def stop(self):
        """Release webcam resources."""
        if self.cap is not None:
            self.cap.release()
            self.is_active = False
            self.logger.info("Webcam stopped")
    
    def __del__(self):
        """Ensure webcam is released on object destruction."""
        self.stop()
