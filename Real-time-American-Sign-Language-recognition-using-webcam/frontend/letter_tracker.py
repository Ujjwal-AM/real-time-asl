"""Letter confirmation tracking component."""
import time
from typing import Optional


class LetterConfirmationTracker:
    """Tracks letter predictions for confirmation logic (Single Responsibility Principle)."""
    
    def __init__(self, confirmation_threshold: float = 1.5, min_confidence: float = 0.7):
        """
        Initialize letter tracker.
        
        Args:
            confirmation_threshold: Time in seconds to confirm a letter
            min_confidence: Minimum confidence threshold for tracking
        """
        self.confirmation_threshold = confirmation_threshold
        self.min_confidence = min_confidence
        self.current_letter: Optional[str] = None
        self.start_time: Optional[float] = None
    
    def update(self, letter: str, confidence: float) -> Optional[str]:
        """
        Update tracker with new prediction.
        
        Returns confirmed letter if threshold met, None otherwise.
        
        Args:
            letter: Predicted letter
            confidence: Prediction confidence
            
        Returns:
            Confirmed letter if threshold met, None otherwise
        """
        # Ignore low confidence predictions
        if confidence < self.min_confidence:
            self.reset()
            return None
        
        current_time = time.time()
        
        # If this is a new letter, start tracking
        if self.current_letter != letter:
            self.current_letter = letter
            self.start_time = current_time
            return None
        
        # If same letter, check if threshold is met
        if self.start_time is not None:
            elapsed_time = current_time - self.start_time
            
            if elapsed_time >= self.confirmation_threshold:
                # Letter confirmed
                confirmed_letter = self.current_letter
                self.reset()
                return confirmed_letter
        
        return None
    
    def reset(self):
        """Reset tracking state."""
        self.current_letter = None
        self.start_time = None
    
    def get_progress(self) -> float:
        """
        Get confirmation progress as a percentage.
        
        Returns:
            Progress percentage (0.0 to 1.0)
        """
        if self.start_time is None:
            return 0.0
        
        elapsed_time = time.time() - self.start_time
        progress = min(elapsed_time / self.confirmation_threshold, 1.0)
        return progress
