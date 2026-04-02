"""FastAPI backend application for ASL Recognition."""
import logging
from datetime import datetime
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from backend.config import settings
from backend.models import PredictionRequest, PredictionResponse, ErrorResponse
from backend.model_manager import ModelManager
from backend.preprocessor import TensorFlowPreprocessor
from backend.predictor import TensorFlowPredictor
from backend.prediction_service import PredictionService
from backend.exceptions import (
    ModelLoadError,
    PreprocessingError,
    PredictionError
)

# Initialize logger
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="ASL Recognition API",
    description="Real-time American Sign Language Recognition API",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components (Dependency Injection)
model_manager = ModelManager()
preprocessor = TensorFlowPreprocessor()
predictor = TensorFlowPredictor(model_manager)
prediction_service = PredictionService(preprocessor, predictor)


@app.on_event("startup")
async def startup_event():
    """Load model on application startup."""
    try:
        logger.info("Starting ASL Recognition API")
        logger.info(f"Loading model from: {settings.model_path}")
        model_manager.load_model(settings.model_path)
        logger.info("Model loaded successfully")
    except ModelLoadError as e:
        logger.error(f"Failed to load model: {str(e)}")
        raise


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "ASL Recognition API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat() + 'Z'
    }


@app.post(
    "/predict",
    response_model=PredictionResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Bad Request"},
        500: {"model": ErrorResponse, "description": "Internal Server Error"}
    }
)
async def predict(request: PredictionRequest):
    """
    Predict ASL letter from image.
    
    Args:
        request: PredictionRequest containing base64-encoded image
        
    Returns:
        PredictionResponse with predicted letter and confidence
        
    Raises:
        HTTPException: If prediction fails
    """
    try:
        # Validate request
        if not request.image_base64:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="image_base64 field is required"
            )
        
        # Make prediction
        response = await prediction_service.predict_from_image(request.image_base64)
        
        return response
        
    except PreprocessingError as e:
        logger.error(f"Preprocessing error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Image preprocessing failed: {str(e)}"
        )
    except PredictionError as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
