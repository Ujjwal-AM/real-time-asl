# Design Document

## Overview

The Real-Time Sign Language Recognition Web Application is a distributed system consisting of a FastAPI backend service and a Streamlit frontend application. The architecture follows SOLID design principles to ensure maintainability, testability, and extensibility. The system processes webcam frames in real-time, classifies ASL gestures using a trained TensorFlow model, and provides text and speech output.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (Streamlit)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Webcam     │  │  UI Manager  │  │ TTS Service  │      │
│  │   Capture    │  │              │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                  │                  │              │
│         └──────────────────┴──────────────────┘              │
│                            │                                 │
│                            │ HTTP/REST                       │
└────────────────────────────┼─────────────────────────────────┘
                             │
┌────────────────────────────┼─────────────────────────────────┐
│                            │                                 │
│                     Backend (FastAPI)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   API        │  │  Prediction  │  │    Model     │      │
│  │   Router     │──│   Service    │──│   Manager    │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                            │                                 │
│                    ┌───────┴────────┐                        │
│                    │                │                        │
│            ┌───────▼──────┐  ┌─────▼──────┐                 │
│            │   Image      │  │   Model    │                 │
│            │ Preprocessor │  │  Loader    │                 │
│            └──────────────┘  └────────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

### Component Diagram

```mermaid
graph TB
    subgraph Frontend
        A[WebcamCapture] --> B[FrameProcessor]
        B --> C[APIClient]
        C --> D[PredictionDisplay]
        D --> E[WordBuffer]
        E --> F[NLPCorrector]
        E --> G[TTSEngine]
    end
    
    subgraph Backend
        H[FastAPIApp] --> I[PredictionRouter]
        I --> J[PredictionService]
        J --> K[IImagePreprocessor]
        J --> L[IModelPredictor]
        K --> M[TensorFlowPreprocessor]
        L --> N[TensorFlowPredictor]
        N --> O[ModelManager]
    end
    
    C -->|HTTP POST| I
```

## Components and Interfaces

### Backend Components

#### 1. IImagePreprocessor (Interface)

**Purpose:** Defines contract for image preprocessing operations (Interface Segregation Principle)

```python
from abc import ABC, abstractmethod
from typing import Any
import numpy as np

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
        """Validate if image is in acceptable format."""
        pass
```

#### 2. TensorFlowPreprocessor (Implementation)

**Purpose:** Implements preprocessing for TensorFlow models (Single Responsibility Principle)

```python
class TensorFlowPreprocessor(IImagePreprocessor):
    """Preprocessor for TensorFlow ASL model."""
    
    def __init__(self, target_size: tuple = (64, 64)):
        self.target_size = target_size
        self.logger = logging.getLogger(__name__)
    
    def preprocess(self, image: Any) -> np.ndarray:
        """Resize, normalize, and format image for TensorFlow model."""
        # Implementation details
        pass
    
    def validate_image(self, image: Any) -> bool:
        """Check image format and dimensions."""
        pass
```

#### 3. IModelPredictor (Interface)

**Purpose:** Defines contract for model prediction operations

```python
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
        """Get list of possible class labels."""
        pass
```

#### 4. TensorFlowPredictor (Implementation)

**Purpose:** Implements prediction using TensorFlow models

```python
class TensorFlowPredictor(IModelPredictor):
    """Predictor using TensorFlow model."""
    
    def __init__(self, model_manager: ModelManager):
        self.model_manager = model_manager
        self.logger = logging.getLogger(__name__)
    
    def predict(self, preprocessed_image: np.ndarray) -> PredictionResult:
        """Execute model inference and return results."""
        pass
    
    def get_class_labels(self) -> List[str]:
        """Return ASL alphabet labels."""
        pass
```

#### 5. ModelManager (Singleton)

**Purpose:** Manages model lifecycle and loading (Single Responsibility Principle)

```python
class ModelManager:
    """Manages TensorFlow model loading and lifecycle."""
    
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def load_model(self, model_path: str) -> None:
        """Load model from file with validation."""
        pass
    
    def get_model(self):
        """Get loaded model instance."""
        pass
    
    def validate_model(self) -> bool:
        """Validate model architecture and input shape."""
        pass
```

#### 6. PredictionService

**Purpose:** Orchestrates preprocessing and prediction (Dependency Inversion Principle)

```python
class PredictionService:
    """Service for handling prediction requests."""
    
    def __init__(
        self,
        preprocessor: IImagePreprocessor,
        predictor: IModelPredictor
    ):
        self.preprocessor = preprocessor
        self.predictor = predictor
        self.logger = logging.getLogger(__name__)
    
    async def predict_from_image(
        self,
        image_data: Any
    ) -> PredictionResponse:
        """
        Process image and return prediction.
        
        Coordinates preprocessing and prediction steps.
        """
        pass
```

#### 7. PredictionRouter

**Purpose:** Handles HTTP routing and request/response formatting

```python
class PredictionRouter:
    """FastAPI router for prediction endpoints."""
    
    def __init__(self, prediction_service: PredictionService):
        self.prediction_service = prediction_service
        self.router = APIRouter()
        self._setup_routes()
    
    def _setup_routes(self):
        """Configure API routes."""
        pass
    
    async def predict_endpoint(self, request: PredictionRequest):
        """Handle /predict POST requests."""
        pass
```

### Frontend Components

#### 8. WebcamCapture

**Purpose:** Manages webcam access and frame capture

```python
class WebcamCapture:
    """Handles webcam initialization and frame capture."""
    
    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.cap = None
        self.is_active = False
    
    def start(self) -> bool:
        """Initialize webcam connection."""
        pass
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """Capture single frame from webcam."""
        pass
    
    def stop(self):
        """Release webcam resources."""
        pass
```

#### 9. APIClient

**Purpose:** Handles communication with backend API

```python
class APIClient:
    """Client for backend API communication."""
    
    def __init__(self, base_url: str, timeout: int = 5):
        self.base_url = base_url
        self.timeout = timeout
        self.session = requests.Session()
    
    async def predict(
        self,
        frame: np.ndarray
    ) -> PredictionResponse:
        """Send frame to backend and get prediction."""
        pass
    
    def health_check(self) -> bool:
        """Check if backend is available."""
        pass
```

#### 10. LetterConfirmationTracker

**Purpose:** Tracks letter stability for confirmation

```python
class LetterConfirmationTracker:
    """Tracks letter predictions for confirmation logic."""
    
    def __init__(self, confirmation_threshold: float = 1.5):
        self.confirmation_threshold = confirmation_threshold
        self.current_letter = None
        self.start_time = None
        self.min_confidence = 0.7
    
    def update(
        self,
        letter: str,
        confidence: float
    ) -> Optional[str]:
        """
        Update tracker with new prediction.
        
        Returns confirmed letter if threshold met, None otherwise.
        """
        pass
    
    def reset(self):
        """Reset tracking state."""
        pass
```

#### 11. WordBuffer

**Purpose:** Manages accumulated word text

```python
class WordBuffer:
    """Manages word formation and buffer operations."""
    
    def __init__(self, max_length: int = 500):
        self.buffer = ""
        self.max_length = max_length
        self.history = []
    
    def add_letter(self, letter: str):
        """Add confirmed letter to buffer."""
        pass
    
    def add_space(self):
        """Add space character."""
        pass
    
    def delete_last(self):
        """Remove last character."""
        pass
    
    def clear(self):
        """Clear entire buffer."""
        pass
    
    def get_text(self) -> str:
        """Get current buffer content."""
        pass
```

#### 12. NLPCorrector

**Purpose:** Applies autocorrection to text

```python
class NLPCorrector:
    """Handles text autocorrection."""
    
    def __init__(self):
        self.spell = Speller(lang='en')
    
    def correct_text(self, text: str) -> CorrectionResult:
        """
        Apply autocorrection to text.
        
        Returns original and corrected text with changes highlighted.
        """
        pass
```

#### 13. TTSEngine

**Purpose:** Converts text to speech

```python
class TTSEngine:
    """Text-to-speech engine wrapper."""
    
    def __init__(self):
        self.engine = pyttsx3.init()
        self._configure_engine()
    
    def speak(self, text: str):
        """Convert text to speech."""
        pass
    
    def set_rate(self, rate: int):
        """Set speech rate."""
        pass
    
    def set_volume(self, volume: float):
        """Set speech volume (0.0 to 1.0)."""
        pass
```

## Data Models

### PredictionRequest

```python
from pydantic import BaseModel, Field
from typing import Optional

class PredictionRequest(BaseModel):
    """Request model for prediction endpoint."""
    
    image_base64: Optional[str] = Field(
        None,
        description="Base64-encoded image string"
    )
    image_bytes: Optional[bytes] = Field(
        None,
        description="Raw image bytes"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "image_base64": "iVBORw0KGgoAAAANSUhEUgA..."
            }
        }
```

### PredictionResponse

```python
class PredictionResponse(BaseModel):
    """Response model for prediction endpoint."""
    
    predicted_letter: str = Field(..., description="Predicted ASL letter")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Prediction confidence")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")
    timestamp: str = Field(..., description="ISO format timestamp")
    
    class Config:
        schema_extra = {
            "example": {
                "predicted_letter": "A",
                "confidence": 0.95,
                "processing_time_ms": 45.2,
                "timestamp": "2026-02-13T10:30:00Z"
            }
        }
```

### PredictionResult

```python
@dataclass
class PredictionResult:
    """Internal prediction result."""
    
    predicted_class: int
    predicted_letter: str
    confidence: float
    all_probabilities: np.ndarray
```

### CorrectionResult

```python
@dataclass
class CorrectionResult:
    """Result of text autocorrection."""
    
    original_text: str
    corrected_text: str
    changes: List[Tuple[str, str]]  # (original_word, corrected_word)
    has_changes: bool
```

## Correctness Properties

A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.

### Property 1: Model Loading Validation

*For any* valid TensorFlow model file at the specified path, loading the model should succeed and the model should accept input shape (None, 64, 64, 3).

**Validates: Requirements 1.1, 1.3**

### Property 2: Image Preprocessing Consistency

*For any* valid image input, preprocessing should produce a numpy array with shape (1, 64, 64, 3) and values in range [0, 1].

**Validates: Requirements 2.1, 2.2, 2.3, 2.4**

### Property 3: Prediction Response Format

*For any* successful prediction request, the response should contain a predicted_letter string, confidence float between 0 and 1, and valid timestamp.

**Validates: Requirements 3.2**

### Property 4: Letter Confirmation Timing

*For any* sequence of identical predictions with confidence >= 0.7 lasting 1.5 seconds, exactly one letter should be added to the word buffer.

**Validates: Requirements 6.1, 6.5**

### Property 5: Special Command Handling

*For any* confirmed "space" prediction, a space character should be added to the buffer, and for any confirmed "del" prediction with non-empty buffer, the last character should be removed.

**Validates: Requirements 7.1, 7.2**

### Property 6: Word Buffer Capacity

*For any* sequence of letter additions, the word buffer should accept up to 500 characters and reject additions beyond that limit.

**Validates: Requirements 8.4**

### Property 7: Autocorrection Preservation

*For any* text input to the NLP corrector, the corrected output should have the same or fewer spelling errors than the input.

**Validates: Requirements 9.2**

### Property 8: TTS Input Validation

*For any* non-empty string passed to the TTS engine, speech output should be generated without errors.

**Validates: Requirements 10.2**

### Property 9: Error Response Format

*For any* failed request, the API should return an appropriate HTTP status code (4xx or 5xx) and a JSON error message with details.

**Validates: Requirements 11.2**

### Property 10: Configuration Validation

*For any* missing required configuration parameter, the system should use a documented default value or fail with a clear error message.

**Validates: Requirements 12.5**

### Property 11: Preprocessing Idempotence

*For any* preprocessed image, applying preprocessing again should produce an equivalent result (within floating-point tolerance).

**Validates: Requirements 2.1, 2.2**

### Property 12: Prediction Determinism

*For any* identical preprocessed image input, the model should produce identical predictions (same class and confidence).

**Validates: Requirements 3.2**

### Property 13: API Response Time

*For any* valid prediction request, 95% of responses should complete within 200ms under normal load.

**Validates: Requirements 3.4**

### Property 14: Webcam Frame Rate

*For any* active webcam session, frames should be captured at a minimum rate of 10 FPS.

**Validates: Requirements 4.2**

### Property 15: Confirmation Reset

*For any* change in predicted letter during the confirmation period, the confirmation timer should reset to zero.

**Validates: Requirements 6.3**

## Error Handling

### Error Hierarchy

```python
class ASLRecognitionError(Exception):
    """Base exception for ASL recognition system."""
    pass

class ModelLoadError(ASLRecognitionError):
    """Error loading or validating model."""
    pass

class PreprocessingError(ASLRecognitionError):
    """Error during image preprocessing."""
    pass

class PredictionError(ASLRecognitionError):
    """Error during model prediction."""
    pass

class WebcamError(ASLRecognitionError):
    """Error accessing or using webcam."""
    pass

class APIConnectionError(ASLRecognitionError):
    """Error connecting to backend API."""
    pass
```

### Error Handling Strategy

1. **Backend Errors**: Return appropriate HTTP status codes with detailed error messages in JSON format
2. **Frontend Errors**: Display user-friendly messages in the UI with retry options
3. **Logging**: Log all errors with full context (stack traces, request data, timestamps)
4. **Retry Logic**: Implement exponential backoff for transient network failures
5. **Graceful Degradation**: Continue operation with reduced functionality when possible

## Testing Strategy

### Unit Tests

- Test each component in isolation with mocked dependencies
- Test image preprocessing with various input formats
- Test prediction service with mock model outputs
- Test letter confirmation logic with time-based scenarios
- Test word buffer operations (add, delete, clear)
- Test NLP correction with known misspellings
- Test TTS engine initialization and configuration

### Property-Based Tests

- Generate random valid images and verify preprocessing output shape and range
- Generate random prediction sequences and verify confirmation timing
- Generate random word buffer operations and verify state consistency
- Generate random API requests and verify response format
- Test model loading with various file paths and formats

### Integration Tests

- Test end-to-end prediction flow from image upload to response
- Test webcam capture and API communication
- Test letter confirmation with real-time predictions
- Test special command handling in complete workflow
- Test error scenarios (missing model, invalid image, network failure)

### Performance Tests

- Measure prediction latency under various loads
- Test concurrent request handling
- Measure memory usage during extended sessions
- Test webcam frame rate consistency

## Deployment Architecture

### Development Environment

```
localhost:8000 (Backend FastAPI)
localhost:8501 (Frontend Streamlit)
```

### Production Environment (Render/Railway)

```
Backend Service:
- FastAPI application
- Gunicorn ASGI server
- Health check endpoint: /health
- Environment variables for configuration

Frontend Service:
- Streamlit application
- Environment variable for backend URL
- Automatic HTTPS

Model Storage:
- Include asl_model.h5 in repository
- Or use cloud storage (S3, GCS) with download on startup
```

### Configuration Management

```python
from pydantic import BaseSettings

class BackendSettings(BaseSettings):
    """Backend configuration from environment variables."""
    
    model_path: str = "model/asl_model.h5"
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: List[str] = ["*"]
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_prefix = "BACKEND_"

class FrontendSettings(BaseSettings):
    """Frontend configuration from environment variables."""
    
    backend_url: str = "http://localhost:8000"
    camera_index: int = 0
    confirmation_threshold: float = 1.5
    min_confidence: float = 0.7
    
    class Config:
        env_file = ".env"
        env_prefix = "FRONTEND_"
```

## SOLID Principles Implementation

### Single Responsibility Principle (SRP)

- **ModelManager**: Only responsible for model loading and lifecycle
- **TensorFlowPreprocessor**: Only responsible for image preprocessing
- **TensorFlowPredictor**: Only responsible for model inference
- **PredictionService**: Only responsible for orchestrating prediction workflow
- **WordBuffer**: Only responsible for text buffer management

### Open/Closed Principle (OCP)

- **IImagePreprocessor**: New preprocessing strategies can be added without modifying existing code
- **IModelPredictor**: New model types (PyTorch, ONNX) can be added by implementing the interface
- System is open for extension (new preprocessors, predictors) but closed for modification

### Liskov Substitution Principle (LSP)

- Any implementation of `IImagePreprocessor` can be substituted without breaking the system
- Any implementation of `IModelPredictor` can be substituted without breaking the system
- Derived classes maintain the contracts defined by their interfaces

### Interface Segregation Principle (ISP)

- **IImagePreprocessor**: Focused interface with only preprocessing methods
- **IModelPredictor**: Focused interface with only prediction methods
- Clients depend only on the methods they use

### Dependency Inversion Principle (DIP)

- **PredictionService** depends on abstractions (`IImagePreprocessor`, `IModelPredictor`) not concrete implementations
- Dependencies are injected through constructors
- High-level modules (PredictionService) don't depend on low-level modules (TensorFlowPreprocessor)

## Security Considerations

1. **Input Validation**: Validate all image inputs for size, format, and content
2. **Rate Limiting**: Implement rate limiting on API endpoints to prevent abuse
3. **CORS Configuration**: Configure CORS appropriately for production
4. **Error Messages**: Don't expose sensitive system information in error messages
5. **File Upload**: Validate file types and sizes for uploaded images
6. **Environment Variables**: Never commit sensitive configuration to version control

## Performance Optimization

1. **Model Caching**: Load model once and reuse across requests
2. **Image Preprocessing**: Optimize resize and normalization operations
3. **Async Operations**: Use async/await for I/O-bound operations
4. **Connection Pooling**: Reuse HTTP connections in frontend
5. **Frame Skipping**: Skip frames if processing falls behind capture rate
6. **Batch Processing**: Consider batching predictions if latency allows

## Monitoring and Observability

1. **Metrics**: Track prediction latency, error rates, and throughput
2. **Logging**: Structured logging with correlation IDs
3. **Health Checks**: Implement /health and /ready endpoints
4. **Alerting**: Set up alerts for high error rates or latency
5. **Tracing**: Consider distributed tracing for debugging
