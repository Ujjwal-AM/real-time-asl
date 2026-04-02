"""Interfaces for ASL Recognition System following Interface Segregation Principle."""
from abc import ABC, abstractmethod
from typing import Any, List
import numpy as np
from dataclasses import dataclass


@dataclass
class PredictionResult:
    """Internal prediction result."""
    predicted_class: int
    predicted_letter: str
    confidence: float
    all_probabilities: np.ndarray


class IImagePreprocessor(ABC):
    """Interface for image preprocessing operations."""
    
    @abstractmethod
    def preprocess(self, image: Any) -> np.ndarray:
        """
        Preprocess an image for model input.
        
        Args:
            image: Raw image data (PIL Image, numpy array, or bytes)
            
        Returns:
            Preprocessed numpy array ready for model inference
            
        Raises:
            PreprocessingError: If preprocessing fails
        """
        pass
    
    @abstractmethod
    def validate_image(self, image: Any) -> bool:
        """
        Validate if image is in acceptable format.
        
        Args:
            image: Image to validate
            
        Returns:
            True if image is valid, False otherwise
        """
        pass


class IModelPredictor(ABC):
    """Interface for model prediction operations."""
    
    @abstractmethod
    def predict(self, preprocessed_image: np.ndarray) -> PredictionResult:
        """
        Make prediction on preprocessed image.
        
        Args:
            preprocessed_image: Preprocessed image array
            
        Returns:
            PredictionResult containing predicted class and confidence
            
        Raises:
            PredictionError: If prediction fails
        """
        pass
    
    @abstractmethod
    def get_class_labels(self) -> List[str]:
        """
        Get list of possible class labels.
        
        Returns:
            List of class label strings
        """
        pass
