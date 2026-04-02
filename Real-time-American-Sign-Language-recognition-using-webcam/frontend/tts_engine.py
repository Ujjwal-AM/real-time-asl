"""Text-to-speech engine component."""
import logging
import pyttsx3


class TTSEngine:
    """Text-to-speech engine wrapper (Single Responsibility Principle)."""
    
    def __init__(self):
        """Initialize TTS engine."""
        self.engine = pyttsx3.init()
        self.logger = logging.getLogger(__name__)
        self._configure_engine()
    
    def _configure_engine(self):
        """Configure default TTS settings."""
        try:
            # Set default properties
            self.engine.setProperty('rate', 150)  # Speed of speech
            self.engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
        except Exception as e:
            self.logger.error(f"Error configuring TTS engine: {str(e)}")
    
    def speak(self, text: str) -> bool:
        """
        Convert text to speech.
        
        Args:
            text: Text to speak
            
        Returns:
            True if speech was successful, False otherwise
        """
        try:
            if not text or not text.strip():
                self.logger.warning("Empty text provided to TTS")
                return False
            
            self.logger.info(f"Speaking: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
            return True
            
        except Exception as e:
            self.logger.error(f"TTS error: {str(e)}")
            return False
    
    def set_rate(self, rate: int):
        """
        Set speech rate.
        
        Args:
            rate: Speech rate (words per minute, typically 100-200)
        """
        try:
            self.engine.setProperty('rate', rate)
        except Exception as e:
            self.logger.error(f"Error setting rate: {str(e)}")
    
    def set_volume(self, volume: float):
        """
        Set speech volume.
        
        Args:
            volume: Volume level (0.0 to 1.0)
        """
        try:
            volume = max(0.0, min(1.0, volume))  # Clamp to valid range
            self.engine.setProperty('volume', volume)
        except Exception as e:
            self.logger.error(f"Error setting volume: {str(e)}")
    
    def stop(self):
        """Stop current speech."""
        try:
            self.engine.stop()
        except Exception as e:
            self.logger.error(f"Error stopping TTS: {str(e)}")
