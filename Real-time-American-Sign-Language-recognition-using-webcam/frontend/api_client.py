"""API client for backend communication."""
import logging
import base64
from typing import Optional, Dict, Any
import requests
import numpy as np
from io import BytesIO
from PIL import Image


class APIClient:
    """Client for backend API communication (Single Responsibility Principle)."""
    
    def __init__(self, base_url: str, timeout: int = 5):
        """
        Initialize API client.
        
        Args:
            base_url: Base URL of the backend API
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.logger = logging.getLogger(__name__)
    
    def predict(self, frame: np.ndarray) -> Optional[Dict[str, Any]]:
        """
        Send frame to backend and get prediction.
        
        Args:
            frame: Numpy array containing the frame (RGB format)
            
        Returns:
            Dictionary containing prediction response, or None if request fails
        """
        try:
            # Convert frame to base64
            image_base64 = self._frame_to_base64(frame)
            
            # Prepare request payload
            payload = {
                "image_base64": image_base64
            }
            
            # Send POST request
            response = self.session.post(
                f"{self.base_url}/predict",
                json=payload,
                timeout=self.timeout
            )
            
            # Check response status
            if response.status_code == 200:
                return response.json()
            else:
                self.logger.error(
                    f"Prediction request failed: {response.status_code} - {response.text}"
                )
                return None
                
        except requests.exceptions.Timeout:
            self.logger.error("Prediction request timed out")
            return None
        except requests.exceptions.ConnectionError:
            self.logger.error("Failed to connect to backend")
            return None
        except Exception as e:
            self.logger.error(f"Prediction request error: {str(e)}")
            return None
    
    def health_check(self) -> bool:
        """
        Check if backend is available.
        
        Returns:
            True if backend is healthy, False otherwise
        """
        try:
            response = self.session.get(
                f"{self.base_url}/health",
                timeout=2
            )
            return response.status_code == 200
        except Exception as e:
            self.logger.error(f"Health check failed: {str(e)}")
            return False
    
    def _frame_to_base64(self, frame: np.ndarray) -> str:
        """
        Convert numpy frame to base64 string.
        
        Args:
            frame: Numpy array containing the frame
            
        Returns:
            Base64-encoded string
        """
        # Convert numpy array to PIL Image
        image = Image.fromarray(frame.astype('uint8'))
        
        # Save to bytes buffer
        buffer = BytesIO()
        image.save(buffer, format='JPEG', quality=85)
        buffer.seek(0)
        
        # Encode to base64
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        
        return image_base64
