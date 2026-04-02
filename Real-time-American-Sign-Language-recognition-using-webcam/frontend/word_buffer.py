"""Word buffer management component."""
from typing import List


class WordBuffer:
    """Manages word formation and buffer operations (Single Responsibility Principle)."""
    
    def __init__(self, max_length: int = 500):
        """
        Initialize word buffer.
        
        Args:
            max_length: Maximum buffer length
        """
        self.buffer = ""
        self.max_length = max_length
        self.history: List[str] = []
    
    def add_letter(self, letter: str):
        """
        Add confirmed letter to buffer.
        
        Args:
            letter: Letter to add
        """
        if len(self.buffer) < self.max_length:
            self.buffer += letter
            self._save_to_history()
    
    def add_space(self):
        """Add space character."""
        if len(self.buffer) < self.max_length:
            self.buffer += " "
            self._save_to_history()
    
    def delete_last(self):
        """Remove last character."""
        if len(self.buffer) > 0:
            self.buffer = self.buffer[:-1]
            self._save_to_history()
    
    def clear(self):
        """Clear entire buffer."""
        self.buffer = ""
        self.history = []
    
    def get_text(self) -> str:
        """
        Get current buffer content.
        
        Returns:
            Current buffer text
        """
        return self.buffer
    
    def set_text(self, text: str):
        """
        Set buffer content.
        
        Args:
            text: New buffer text
        """
        self.buffer = text[:self.max_length]
        self._save_to_history()
    
    def _save_to_history(self):
        """Save current state to history."""
        self.history.append(self.buffer)
        # Keep only last 100 states
        if len(self.history) > 100:
            self.history = self.history[-100:]
