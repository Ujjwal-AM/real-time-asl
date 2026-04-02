"""Custom exceptions for ASL Recognition System."""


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
