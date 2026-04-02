"""Pydantic models for API requests and responses."""
from pydantic import BaseModel, Field
from typing import Optional


class PredictionRequest(BaseModel):
    """Request model for prediction endpoint."""
    
    image_base64: Optional[str] = Field(
        None,
        description="Base64-encoded image string"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_base64": "iVBORw0KGgoAAAANSUhEUgA..."
            }
        }


class PredictionResponse(BaseModel):
    """Response model for prediction endpoint."""
    
    predicted_letter: str = Field(..., description="Predicted ASL letter")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")
    timestamp: str = Field(..., description="ISO format timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "predicted_letter": "A",
                "confidence": 0.95,
                "processing_time_ms": 45.2,
                "timestamp": "2026-02-14T10:30:00Z"
            }
        }


class ErrorResponse(BaseModel):
    """Error response model."""
    
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    timestamp: str = Field(..., description="ISO format timestamp")
