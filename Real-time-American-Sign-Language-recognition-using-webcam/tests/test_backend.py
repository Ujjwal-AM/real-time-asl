"""Unit tests for backend components."""
import pytest
import numpy as np
from backend.exceptions import PreprocessingError, PredictionError
from backend.preprocessor import TensorFlowPreprocessor
from frontend.word_buffer import WordBuffer
from PIL import Image


class TestTensorFlowPreprocessor:
    """Test image preprocessing."""
    
    def test_preprocess_valid_image(self):
        """Test preprocessing with valid image."""
        preprocessor = TensorFlowPreprocessor()
        
        # Create test image
        test_image = Image.new('RGB', (100, 100), color='red')
        
        # Preprocess
        result = preprocessor.preprocess(test_image)
        
        # Verify shape
        assert result.shape == (1, 64, 64, 3)
        
        # Verify normalization
        assert result.min() >= 0.0
        assert result.max() <= 1.0
    
    def test_preprocess_numpy_array(self):
        """Test preprocessing with numpy array."""
        preprocessor = TensorFlowPreprocessor()
        
        # Create test array
        test_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        
        # Preprocess
        result = preprocessor.preprocess(test_array)
        
        # Verify shape
        assert result.shape == (1, 64, 64, 3)
    
    def test_validate_image_valid(self):
        """Test image validation with valid image."""
        preprocessor = TensorFlowPreprocessor()
        test_image = Image.new('RGB', (100, 100))
        
        assert preprocessor.validate_image(test_image) is True
    
    def test_validate_image_invalid(self):
        """Test image validation with invalid input."""
        preprocessor = TensorFlowPreprocessor()
        
        assert preprocessor.validate_image("invalid") is False
        assert preprocessor.validate_image(None) is False


class TestWordBuffer:
    """Test word buffer operations."""
    
    def test_add_letter(self):
        """Test adding letters to buffer."""
        buffer = WordBuffer()
        
        buffer.add_letter('H')
        buffer.add_letter('E')
        buffer.add_letter('L')
        buffer.add_letter('L')
        buffer.add_letter('O')
        
        assert buffer.get_text() == 'HELLO'
    
    def test_add_space(self):
        """Test adding space to buffer."""
        buffer = WordBuffer()
        
        buffer.add_letter('H')
        buffer.add_letter('I')
        buffer.add_space()
        buffer.add_letter('Y')
        buffer.add_letter('O')
        buffer.add_letter('U')
        
        assert buffer.get_text() == 'HI YOU'
    
    def test_delete_last(self):
        """Test deleting last character."""
        buffer = WordBuffer()
        
        buffer.add_letter('H')
        buffer.add_letter('E')
        buffer.add_letter('L')
        buffer.add_letter('L')
        buffer.add_letter('O')
        buffer.delete_last()
        
        assert buffer.get_text() == 'HELL'
    
    def test_delete_empty_buffer(self):
        """Test deleting from empty buffer."""
        buffer = WordBuffer()
        buffer.delete_last()
        
        assert buffer.get_text() == ''
    
    def test_clear(self):
        """Test clearing buffer."""
        buffer = WordBuffer()
        
        buffer.add_letter('T')
        buffer.add_letter('E')
        buffer.add_letter('S')
        buffer.add_letter('T')
        buffer.clear()
        
        assert buffer.get_text() == ''
    
    def test_max_length(self):
        """Test buffer max length."""
        buffer = WordBuffer(max_length=5)
        
        for i in range(10):
            buffer.add_letter('A')
        
        assert len(buffer.get_text()) == 5


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
