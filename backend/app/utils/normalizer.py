"""
Advanced text normalization utilities with comprehensive preprocessing capabilities
"""
import re
import unicodedata
import string
from typing import str, Dict, List, Optional, Tuple
from collections import Counter
import html

class TextNormalizer:
    def __init__(self):
        # Enhanced whitespace patterns
        self.whitespace_pattern = re.compile(r'\s+')
        self.punctuation_pattern = re.compile(r'[^\w\s]')
        
        # URL and email patterns
        self.url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        
        # Social media patterns
        self.hashtag_pattern = re.compile(r'#\w+')
        self.mention_pattern = re.compile(r'@\w+')
        
        # Number and date patterns
        self.number_pattern = re.compile(r'\b\d+(?:\.\d+)?\b')
        self.date_pattern = re.compile(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b')
        self.time_pattern = re.compile(r'\b\d{1,2}:\d{2}(?::\d{2})?\s*(?:AM|PM|am|pm)?\b')
        
        # Excessive punctuation patterns
        self.excessive_punct_patterns = {
            'exclamation': re.compile(r'!{2,}'),
            'question': re.compile(r'\?{2,}'),
            'period': re.compile(r'\.{3,}'),
            'comma': re.compile(r',{2,}'),
            'dash': re.compile(r'-{2,}')
        }
        
        # Emoticon and emoji patterns
        self.emoticon_pattern = re.compile(r'[:;=8][\-o\*\']?[\)\]\(\[dDpP/\:\}\{@\|\\]')
        self.emoji_pattern = re.compile(
            r'[\U0001F600-\U0001F64F]|[\U0001F300-\U0001F5FF]|[\U0001F680-\U0001F6FF]|[\U0001F1E0-\U0001F1FF]'
        )
        
        # Common contractions
        self.contractions = {
            "ain't": "is not", "aren't": "are not", "can't": "cannot",
            "couldn't": "could not", "didn't": "did not", "doesn't": "does not",
            "don't": "do not", "hadn't": "had not", "hasn't": "has not",
            "haven't": "have not", "he'd": "he would", "he'll": "he will",
            "he's": "he is", "i'd": "i would", "i'll": "i will",
            "i'm": "i am", "i've": "i have", "isn't": "is not",
            "it'd": "it would", "it'll": "it will", "it's": "it is",
            "let's": "let us", "shouldn't": "should not", "that's": "that is",
            "there's": "there is", "they'd": "they would", "they'll": "they will",
            "they're": "they are", "they've": "they have", "we'd": "we would",
            "we're": "we are", "we've": "we have", "weren't": "were not",
            "what's": "what is", "where's": "where is", "who's": "who is",
            "won't": "will not", "wouldn't": "would not", "you'd": "you would",
            "you'll": "you will", "you're": "you are", "you've": "you have"
        }
        
        # Slang and informal language mappings
        self.slang_mappings = {
            "gonna": "going to", "wanna": "want to", "gotta": "got to",
            "kinda": "kind of", "sorta": "sort of", "dunno": "do not know",
            "yeah": "yes", "nah": "no", "yep": "yes", "nope": "no",
            "ok": "okay", "thru": "through", "tho": "though",
            "ur": "your", "u": "you", "r": "are", "n": "and"
        }
    
    def normalize(self, text: str, level: str = "standard") -> str:
        """
        Normalize text with different levels of processing
        
        Args:
            text: Input text to normalize
            level: Normalization level - "minimal", "standard", "aggressive"
        """
        if not text:
            return ""
        
        # Start with basic cleaning
        normalized = self._basic_normalize(text)
        
        if level in ["standard", "aggressive"]:
            normalized = self._standard_normalize(normalized)
        
        if level == "aggressive":
            normalized = self._aggressive_normalize(normalized)
        
        return normalized
    
    def _basic_normalize(self, text: str) -> str:
        """Basic normalization - minimal processing"""
        # Decode HTML entities
        text = html.unescape(text)
        
        # Normalize unicode characters
        text = unicodedata.normalize('NFKD', text)
        
        # Normalize whitespace
        text = self.whitespace_pattern.sub(' ', text)
        
        # Remove extra spaces and trim
        text = text.strip()
        
        return text
    
    def _standard_normalize(self, text: str) -> str:
        """Standard normalization - moderate processing"""
        # Convert to lowercase
        text = text.lower()
        
        # Expand contractions
        text = self._expand_contractions(text)
        
        # Normalize excessive punctuation
        text = self._normalize_punctuation(text)
        
        # Remove or replace URLs and emails
        text = self._handle_urls_emails(text)
        
        # Handle social media elements
        text = self._handle_social_media(text)
        
        return text
    
    def _aggressive_normalize(self, text: str) -> str:
        """Aggressive normalization - extensive processing"""
        # Expand slang and informal language
        text = self._expand_slang(text)
        
        # Remove or normalize numbers and dates
        text = self._normalize_numbers_dates(text)
        
        # Remove emoticons and emojis
        text = self._remove_emoticons_emojis(text)
        
        # Additional punctuation cleanup
        text = self._aggressive_punctuation_cleanup(text)
        
        return text
    
    def remove_punctuation(self, text: str, preserve_sentence_structure: bool = False) -> str:
        """
        Remove punctuation with options to preserve sentence structure
        """
        if preserve_sentence_structure:
            # Keep sentence-ending punctuation
            text = re.sub(r'[^\w\s.!?]', ' ', text)
        else:
            text = self.punctuation_pattern.sub(' ', text)
        
        # Normalize whitespace after punctuation removal
        text = self.whitespace_pattern.sub(' ', text)
        return text.strip()
    
    def normalize_for_comparison(self, text: str) -> str:
        """
        Normalize text specifically for comparison operations
        """
        text = self.normalize(text, level="aggressive")
        text = self.remove_punctuation(text)
        text = self.whitespace_pattern.sub(' ', text)
        
        # Remove common stop words for better comparison
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        words = text.split()
        filtered_words = [word for word in words if word not in stop_words]
        
        return ' '.join(filtered_words).strip()
    
    def preserve_structure_normalize(self, text: str) -> str:
        """
        Normalize while preserving document structure (paragraphs, line breaks)
        """
        # Split into paragraphs
        paragraphs = text.split('\n\n')
        normalized_paragraphs = []
        
        for paragraph in paragraphs:
            # Split into lines
            lines = paragraph.split('\n')
            normalized_lines = []
            
            for line in lines:
                # Normalize each line while preserving structure
                normalized_line = self._basic_normalize(line)
                if normalized_line:  # Only keep non-empty lines
                    normalized_lines.append(normalized_line)
            
            if normalized_lines:
                normalized_paragraphs.append('\n'.join(normalized_lines))
        
        return '\n\n'.join(normalized_paragraphs)
    
    def clean_for_analysis(self, text: str, preserve_bias_indicators: bool = True) -> str:
        """
        Clean text specifically for bias analysis while preserving important indicators
        """
        # Start with basic normalization
        cleaned = self._basic_normalize(text)
        
        # Remove URLs and emails (they don't contribute to bias analysis)
        cleaned = self.url_pattern.sub(' ', cleaned)
        cleaned = self.email_pattern.sub(' ', cleaned)
        
        # Normalize excessive punctuation but preserve emphasis
        cleaned = self._normalize_punctuation(cleaned, preserve_emphasis=True)
        
        if not preserve_bias_indicators:
            # More aggressive cleaning if bias indicators don't need preservation
            cleaned = cleaned.lower()
            cleaned = self._expand_contractions(cleaned)
        
        # Final whitespace normalization
        cleaned = self.whitespace_pattern.sub(' ', cleaned)
        return cleaned.strip()
    
    def extract_and_normalize_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract and normalize various entities from text
        """
        entities = {
            'urls': [],
            'emails': [],
            'hashtags': [],
            'mentions': [],
            'numbers': [],
            'dates': [],
            'times': []
        }
        
        # Extract URLs
        entities['urls'] = [match.group() for match in self.url_pattern.finditer(text)]
        
        # Extract emails
        entities['emails'] = [match.group() for match in self.email_pattern.finditer(text)]
        
        # Extract hashtags
        entities['hashtags'] = [match.group() for match in self.hashtag_pattern.finditer(text)]
        
        # Extract mentions
        entities['mentions'] = [match.group() for match in self.mention_pattern.finditer(text)]
        
        # Extract numbers
        entities['numbers'] = [match.group() for match in self.number_pattern.finditer(text)]
        
        # Extract dates
        entities['dates'] = [match.group() for match in self.date_pattern.finditer(text)]
        
        # Extract times
        entities['times'] = [match.group() for match in self.time_pattern.finditer(text)]
        
        return entities
    
    def _expand_contractions(self, text: str) -> str:
        """Expand contractions to full forms"""
        words = text.split()
        expanded_words = []
        
        for word in words:
            # Remove punctuation for matching
            clean_word = word.lower().strip(string.punctuation)
            
            if clean_word in self.contractions:
                # Preserve original capitalization pattern
                if word[0].isupper():
                    expanded = self.contractions[clean_word].capitalize()
                else:
                    expanded = self.contractions[clean_word]
                expanded_words.append(expanded)
            else:
                expanded_words.append(word)
        
        return ' '.join(expanded_words)
    
    def _expand_slang(self, text: str) -> str:
        """Expand slang and informal language"""
        words = text.split()
        expanded_words = []
        
        for word in words:
            clean_word = word.lower().strip(string.punctuation)
            
            if clean_word in self.slang_mappings:
                expanded_words.append(self.slang_mappings[clean_word])
            else:
                expanded_words.append(word)
        
        return ' '.join(expanded_words)
    
    def _normalize_punctuation(self, text: str, preserve_emphasis: bool = False) -> str:
        """Normalize excessive punctuation"""
        for punct_type, pattern in self.excessive_punct_patterns.items():
            if preserve_emphasis and punct_type in ['exclamation', 'question']:
                # Reduce but don't eliminate emphasis punctuation
                if punct_type == 'exclamation':
                    text = pattern.sub('!', text)
                elif punct_type == 'question':
                    text = pattern.sub('?', text)
            else:
                # Replace with single instance
                replacement = {'exclamation': '!', 'question': '?', 'period': '...', 
                             'comma': ',', 'dash': '-'}[punct_type]
                text = pattern.sub(replacement, text)
        
        return text
    
    def _handle_urls_emails(self, text: str, replacement: str = ' ') -> str:
        """Handle URLs and email addresses"""
        text = self.url_pattern.sub(replacement, text)
        text = self.email_pattern.sub(replacement, text)
        return text
    
    def _handle_social_media(self, text: str, keep_hashtags: bool = False, keep_mentions: bool = False) -> str:
        """Handle social media elements"""
        if not keep_hashtags:
            text = self.hashtag_pattern.sub(' ', text)
        
        if not keep_mentions:
            text = self.mention_pattern.sub(' ', text)
        
        return text
    
    def _normalize_numbers_dates(self, text: str) -> str:
        """Normalize numbers and dates"""
        # Replace specific numbers with generic tokens
        text = self.number_pattern.sub('[NUMBER]', text)
        text = self.date_pattern.sub('[DATE]', text)
        text = self.time_pattern.sub('[TIME]', text)
        
        return text
    
    def _remove_emoticons_emojis(self, text: str) -> str:
        """Remove emoticons and emojis"""
        text = self.emoticon_pattern.sub(' ', text)
        text = self.emoji_pattern.sub(' ', text)
        return text
    
    def _aggressive_punctuation_cleanup(self, text: str) -> str:
        """Aggressive punctuation cleanup"""
        # Remove most punctuation except sentence endings
        text = re.sub(r'[^\w\s.!?]', ' ', text)
        
        # Normalize multiple sentence endings
        text = re.sub(r'[.!?]+', '.', text)
        
        return text
    
    def get_normalization_stats(self, original: str, normalized: str) -> Dict[str, any]:
        """Get statistics about the normalization process"""
        return {
            'original_length': len(original),
            'normalized_length': len(normalized),
            'length_reduction': len(original) - len(normalized),
            'original_word_count': len(original.split()),
            'normalized_word_count': len(normalized.split()),
            'word_count_change': len(original.split()) - len(normalized.split()),
            'character_reduction_percent': ((len(original) - len(normalized)) / len(original) * 100) if original else 0,
            'whitespace_normalized': len(re.findall(r'\s+', original)) != len(re.findall(r'\s+', normalized))
        }
    
    def batch_normalize(self, texts: List[str], level: str = "standard") -> List[str]:
        """Normalize a batch of texts efficiently"""
        return [self.normalize(text, level) for text in texts]
    
    def smart_case_normalize(self, text: str) -> str:
        """Smart case normalization that preserves proper nouns and acronyms"""
        words = text.split()
        normalized_words = []
        
        for word in words:
            # Keep acronyms (all caps, 2+ letters)
            if len(word) >= 2 and word.isupper() and word.isalpha():
                normalized_words.append(word)
            # Keep proper nouns (capitalized words not at sentence start)
            elif word[0].isupper() and len(word) > 1 and word[1:].islower():
                # Check if it's likely a proper noun vs sentence start
                normalized_words.append(word)
            else:
                normalized_words.append(word.lower())
        
        return ' '.join(normalized_words)