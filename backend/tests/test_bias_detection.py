"""
Tests for bias detection functionality
"""
import pytest
from app.core.bias_detector import BiasDetector
from app.utils.text_splitter import TextSplitter
from app.utils.normalizer import TextNormalizer

class TestBiasDetector:
    def setup_method(self):
        self.detector = BiasDetector()
    
    def test_gender_bias_detection(self):
        text = "Women are naturally more emotional than men."
        result = self.detector.detect_bias(text)
        
        assert result["bias_detected"] == True
        assert "gender" in result["bias_types"]
        assert result["confidence_score"] > 0.0
    
    def test_no_bias_detection(self):
        text = "The weather is nice today."
        result = self.detector.detect_bias(text)
        
        assert result["bias_detected"] == False
        assert len(result["bias_types"]) == 0
        assert result["confidence_score"] == 0.0
    
    def test_multiple_bias_types(self):
        text = "Young women are too emotional to be good leaders."
        result = self.detector.detect_bias(text)
        
        assert result["bias_detected"] == True
        assert len(result["bias_types"]) >= 1
    
    def test_confidence_scoring(self):
        high_bias_text = "All women are bad drivers and men are naturally better at math."
        low_bias_text = "She seems emotional today."
        
        high_result = self.detector.detect_bias(high_bias_text)
        low_result = self.detector.detect_bias(low_bias_text)
        
        assert high_result["confidence_score"] > low_result["confidence_score"]

class TestTextSplitter:
    def setup_method(self):
        self.splitter = TextSplitter()
    
    def test_sentence_splitting(self):
        text = "This is sentence one. This is sentence two! Is this sentence three?"
        sentences = self.splitter.split_sentences(text)
        
        assert len(sentences) == 3
        assert "This is sentence one" in sentences[0]
    
    def test_abbreviation_handling(self):
        text = "Dr. Smith went to the store. He bought milk."
        sentences = self.splitter.split_sentences(text)
        
        # Should not split on "Dr."
        assert len(sentences) == 2
    
    def test_paragraph_splitting(self):
        text = "Paragraph one.\n\nParagraph two."
        paragraphs = self.splitter.split_paragraphs(text)
        
        assert len(paragraphs) == 2

class TestTextNormalizer:
    def setup_method(self):
        self.normalizer = TextNormalizer()
    
    def test_basic_normalization(self):
        text = "  THIS IS   UPPERCASE  TEXT  "
        normalized = self.normalizer.normalize(text)
        
        assert normalized == "this is uppercase text"
    
    def test_punctuation_removal(self):
        text = "Hello, world! How are you?"
        no_punct = self.normalizer.remove_punctuation(text)
        
        assert "," not in no_punct
        assert "!" not in no_punct
        assert "?" not in no_punct
    
    def test_url_cleaning(self):
        text = "Check out https://example.com for more info."
        cleaned = self.normalizer.clean_for_analysis(text)
        
        assert "https://example.com" not in cleaned