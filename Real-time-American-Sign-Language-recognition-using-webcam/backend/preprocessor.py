"""Image preprocessing implementation."""
import logging
import base64
import io
from typing import Any
import numpy as np
from PIL import Image
from backend.interfaces import IImagePreprocessor
from backend.exceptions import PreprocessingError


class TensorFlowPreprocessor(IImagePreprocessor):
    """Preprocessor for TensorFlow ASL model (Single Responsibility Principle)."""
    
    def __init__(self, target_size: tuple = (64, 64)):
        """
        Initialize preprocessor.
        
        Args:
            target_size: Target image size (width, height)
        """
        self.target_size = target_size
        self.logger = logging.getLogger(__name__)
    
    def preprocess(self, image: Any) -> np.ndarray:
        """
        Resize, normalize, and format image for TensorFlow model.
        
        Args:
            image: Raw image data (base64 string, PIL Image, or numpy array)
            
        Returns:
            Preprocessed numpy array with shape (1, 64, 64, 3) and values in [0, 1]
            
        Raises:
            PreprocessingError: If preprocessing fails
        """
        try:
            # Convert input to PIL Image
            pil_image = self._to_pil_image(image)
            
            # Validate image
            if not self.validate_image(pil_image):
                raise PreprocessingError("Image validation failed")
            
            # Convert to RGB if needed
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Resize to target size
            pil_image = pil_image.resize(self.target_size, Image.Resampling.LANCZOS)
            
            # Convert to numpy array
            img_array = np.array(pil_image, dtype=np.float32)
            
            # Normalize pixel values to [0, 1]
            img_array = img_array / 255.0
            
            # Add batch dimension
            img_array = np.expand_dims(img_array, axis=0)
            
            self.logger.debug(f"Preprocessed image shape: {img_array.shape}")
            
            return img_array
            
        except Exception as e:
            if isinstance(e, PreprocessingError):
                raise
            raise PreprocessingError(f"Preprocessing failed: {str(e)}")
    
    def validate_image(self, image: Any) -> bool:
        """
        Check image format and dimensions.
        
        Args:
            image: Image to validate
            
        Returns:
            True if image is valid, False otherwise
        """
        try:
            if isinstance(image, Image.Image):
                # Check if image has valid dimensions
                if image.width == 0 or image.height == 0:
                    return False
                return True
            elif isinstance(image, np.ndarray):
                # Check if array has valid shape
                if len(image.shape) < 2:
                    return False
                return True
            return False
        except Exception as e:
            self.logger.error(f"Image validation error: {str(e)}")
            return False
    
    def _to_pil_image(self, image: Any) -> Image.Image:
        """
        Convert various image formats to PIL Image.
        
        Args:
            image: Image in various formats
            
        Returns:
            PIL Image object
            
        Raises:
            PreprocessingError: If conversion fails
        """
        try:
            if isinstance(image, str):
                # Assume base64 encoded string
                image_data = base64.b64decode(image)
                return Image.open(io.BytesIO(image_data))
            elif isinstance(image, bytes):
                return Image.open(io.BytesIO(image))
            elif isinstance(image, Image.Image):
                return image
            elif isinstance(image, np.ndarray):
                return Image.fromarray(image.astype('uint8'))
            else:
                raise PreprocessingError(f"Unsupported image type: {type(image)}")
        except Exception as e:
            raise PreprocessingError(f"Failed to convert image: {str(e)}")
