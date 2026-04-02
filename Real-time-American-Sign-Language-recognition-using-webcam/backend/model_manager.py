"""Model manager for loading and managing TensorFlow model."""
import logging
import os
from typing import Optional
import tensorflow as tf
from backend.exceptions import ModelLoadError


class ModelManager:
    """Manages TensorFlow model loading and lifecycle (Singleton pattern)."""
    
    _instance: Optional['ModelManager'] = None
    _model: Optional[tf.keras.Model] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def load_model(self, model_path: str) -> None:
        """
        Load model from file with validation.
        
        Args:
            model_path: Path to the model file
            
        Raises:
            ModelLoadError: If model loading or validation fails
        """
        try:
            if not os.path.exists(model_path):
                raise ModelLoadError(f"Model file not found: {model_path}")
            
            self.logger.info(f"Loading model from {model_path}")
            self._model = tf.keras.models.load_model(model_path)
            
            if not self.validate_model():
                raise ModelLoadError("Model validation failed: incorrect input shape")
            
            self.logger.info("Model loaded and validated successfully")
            
        except Exception as e:
            if isinstance(e, ModelLoadError):
                raise
            raise ModelLoadError(f"Failed to load model: {str(e)}")
    
    def get_model(self) -> tf.keras.Model:
        """
        Get loaded model instance.
        
        Returns:
            Loaded TensorFlow model
            
        Raises:
            ModelLoadError: If model is not loaded
        """
        if self._model is None:
            raise ModelLoadError("Model not loaded. Call load_model() first.")
        return self._model
    
    def validate_model(self) -> bool:
        """
        Validate model architecture and input shape.
        
        Returns:
            True if model is valid, False otherwise
        """
        if self._model is None:
            return False
        
        try:
            # Check if model has expected input shape (None, 64, 64, 3)
            input_shape = self._model.input_shape
            expected_shape = (None, 64, 64, 3)
            
            if input_shape != expected_shape:
                self.logger.error(f"Invalid input shape: {input_shape}, expected {expected_shape}")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Model validation error: {str(e)}")
            return False
