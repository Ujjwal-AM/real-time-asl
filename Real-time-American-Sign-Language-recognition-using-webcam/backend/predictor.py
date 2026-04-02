"""Model prediction implementation."""
import logging
from typing import List
import numpy as np
from backend.interfaces import IModelPredictor, PredictionResult
from backend.model_manager import ModelManager
from backend.exceptions import PredictionError


class TensorFlowPredictor(IModelPredictor):
    """Predictor using TensorFlow model (Single Responsibility Principle)."""
    
    # ASL alphabet labels (29 classes: A-Z, space, del, nothing)
    CLASS_LABELS = [
        'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M',
        'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z',
        'del', 'nothing', 'space'
    ]
    
    def __init__(self, model_manager: ModelManager):
        """
        Initialize predictor.
        
        Args:
            model_manager: ModelManager instance for accessing the model
        """
        self.model_manager = model_manager
        self.logger = logging.getLogger(__name__)
    
    def predict(self, preprocessed_image: np.ndarray) -> PredictionResult:
        """
        Execute model inference and return results.
        
        Args:
            preprocessed_image: Preprocessed image array with shape (1, 64, 64, 3)
            
        Returns:
            PredictionResult containing predicted class, letter, and confidence
            
        Raises:
            PredictionError: If prediction fails
        """
        try:
            # Get model from manager
            model = self.model_manager.get_model()
            
            # Validate input shape
            if preprocessed_image.shape != (1, 64, 64, 3):
                raise PredictionError(
                    f"Invalid input shape: {preprocessed_image.shape}, expected (1, 64, 64, 3)"
                )
            
            # Make prediction
            predictions = model.predict(preprocessed_image, verbose=0)
            
            # Get predicted class and confidence
            predicted_class = int(np.argmax(predictions[0]))
            confidence = float(predictions[0][predicted_class])
            
            # Get predicted letter
            predicted_letter = self.CLASS_LABELS[predicted_class]
            
            self.logger.debug(
                f"Prediction: {predicted_letter} (class {predicted_class}) "
                f"with confidence {confidence:.4f}"
            )
            
            return PredictionResult(
                predicted_class=predicted_class,
                predicted_letter=predicted_letter,
                confidence=confidence,
                all_probabilities=predictions[0]
            )
            
        except Exception as e:
            if isinstance(e, PredictionError):
                raise
            raise PredictionError(f"Prediction failed: {str(e)}")
    
    def get_class_labels(self) -> List[str]:
        """
        Return ASL alphabet labels.
        
        Returns:
            List of class label strings
        """
        return self.CLASS_LABELS.copy()
