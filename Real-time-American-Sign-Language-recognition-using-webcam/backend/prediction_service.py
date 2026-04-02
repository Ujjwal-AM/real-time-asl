"""Prediction service orchestrating preprocessing and prediction."""
import logging
import time
from datetime import datetime
from typing import Any
from backend.interfaces import IImagePreprocessor, IModelPredictor
from backend.models import PredictionResponse
from backend.exceptions import PreprocessingError, PredictionError


class PredictionService:
    """Service for handling prediction requests (Dependency Inversion Principle)."""
    
    def __init__(
        self,
        preprocessor: IImagePreprocessor,
        predictor: IModelPredictor
    ):
        """
        Initialize prediction service.
        
        Args:
            preprocessor: Image preprocessor implementation
            predictor: Model predictor implementation
        """
        self.preprocessor = preprocessor
        self.predictor = predictor
        self.logger = logging.getLogger(__name__)
    
    async def predict_from_image(self, image_data: Any) -> PredictionResponse:
        """
        Process image and return prediction.
        
        Coordinates preprocessing and prediction steps.
        
        Args:
            image_data: Raw image data (base64 string, bytes, etc.)
            
        Returns:
            PredictionResponse with predicted letter and confidence
            
        Raises:
            PreprocessingError: If image preprocessing fails
            PredictionError: If model prediction fails
        """
        start_time = time.time()
        
        try:
            # Preprocess image
            self.logger.debug("Preprocessing image")
            preprocessed_image = self.preprocessor.preprocess(image_data)
            
            # Make prediction
            self.logger.debug("Making prediction")
            result = self.predictor.predict(preprocessed_image)
            
            # Calculate processing time
            processing_time_ms = (time.time() - start_time) * 1000
            
            # Create response
            response = PredictionResponse(
                predicted_letter=result.predicted_letter,
                confidence=result.confidence,
                processing_time_ms=processing_time_ms,
                timestamp=datetime.utcnow().isoformat() + 'Z'
            )
            
            self.logger.info(
                f"Prediction completed: {result.predicted_letter} "
                f"({result.confidence:.4f}) in {processing_time_ms:.2f}ms"
            )
            
            return response
            
        except (PreprocessingError, PredictionError) as e:
            self.logger.error(f"Prediction service error: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error in prediction service: {str(e)}")
            raise PredictionError(f"Prediction service failed: {str(e)}")
