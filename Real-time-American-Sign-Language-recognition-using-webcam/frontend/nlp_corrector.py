"""NLP autocorrection component."""
import logging
from typing import List, Tuple
from dataclasses import dataclass
from autocorrect import Speller


@dataclass
class CorrectionResult:
    """Result of text autocorrection."""
    original_text: str
    corrected_text: str
    changes: List[Tuple[str, str]]  # (original_word, corrected_word)
    has_changes: bool


class NLPCorrector:
    """Handles text autocorrection (Single Responsibility Principle)."""
    
    def __init__(self, lang: str = 'en'):
        """
        Initialize NLP corrector.
        
        Args:
            lang: Language code for spell checker
        """
        self.spell = Speller(lang=lang)
        self.logger = logging.getLogger(__name__)
    
    def correct_text(self, text: str) -> CorrectionResult:
        """
        Apply autocorrection to text.
        
        Returns original and corrected text with changes highlighted.
        
        Args:
            text: Text to correct
            
        Returns:
            CorrectionResult containing original and corrected text
        """
        try:
            if not text or not text.strip():
                return CorrectionResult(
                    original_text=text,
                    corrected_text=text,
                    changes=[],
                    has_changes=False
                )
            
            # Split text into words
            words = text.split()
            corrected_words = []
            changes = []
            
            # Correct each word
            for word in words:
                corrected_word = self.spell(word)
                corrected_words.append(corrected_word)
                
                # Track changes
                if word != corrected_word:
                    changes.append((word, corrected_word))
            
            # Reconstruct text
            corrected_text = ' '.join(corrected_words)
            
            return CorrectionResult(
                original_text=text,
                corrected_text=corrected_text,
                changes=changes,
                has_changes=len(changes) > 0
            )
            
        except Exception as e:
            self.logger.error(f"Autocorrection error: {str(e)}")
            return CorrectionResult(
                original_text=text,
                corrected_text=text,
                changes=[],
                has_changes=False
            )
