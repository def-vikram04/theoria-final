"""
Advanced text splitting utilities for comprehensive text processing
"""
import re
import string
from typing import List, Dict, Any, Tuple, Optional
from collections import Counter
import unicodedata

class TextSplitter:
    def __init__(self):
        # Enhanced sentence ending patterns
        self.sentence_endings = r'[.!?]+(?:\s+|$)'
        self.paragraph_separator = r'\n\s*\n'
        
        # Common abbreviations that shouldn't trigger sentence breaks
        self.abbreviations = {
            'Mr.', 'Mrs.', 'Ms.', 'Dr.', 'Prof.', 'Sr.', 'Jr.',
            'Inc.', 'Ltd.', 'Corp.', 'Co.', 'LLC', 'vs.', 'etc.',
            'i.e.', 'e.g.', 'cf.', 'al.', 'Ph.D.', 'M.D.', 'B.A.',
            'M.A.', 'B.S.', 'M.S.', 'U.S.', 'U.K.', 'U.N.',
            'Jan.', 'Feb.', 'Mar.', 'Apr.', 'Jun.', 'Jul.', 'Aug.',
            'Sep.', 'Oct.', 'Nov.', 'Dec.', 'Mon.', 'Tue.', 'Wed.',
            'Thu.', 'Fri.', 'Sat.', 'Sun.', 'Ave.', 'St.', 'Rd.',
            'Blvd.', 'Apt.', 'Ste.', 'Dept.', 'Gov.', 'Rep.', 'Sen.'
        }
        
        # Quotation and dialogue patterns
        self.quote_patterns = [
            r'"[^"]*"',  # Double quotes
            r"'[^']*'",  # Single quotes
            r'"[^"]*"',  # Smart quotes
            r''[^']*'',  # Smart single quotes
        ]
        
        # Sentence complexity indicators
        self.complexity_indicators = {
            'conjunctions': ['and', 'but', 'or', 'nor', 'for', 'so', 'yet'],
            'subordinating': ['because', 'since', 'although', 'while', 'if', 'when', 'where'],
            'transitions': ['however', 'therefore', 'moreover', 'furthermore', 'nevertheless']
        }
    
    def split_sentences(self, text: str, preserve_structure: bool = False) -> List[str]:
        """
        Split text into sentences with advanced handling of edge cases
        """
        if not text or not text.strip():
            return []
        
        # Preprocess text to handle abbreviations
        processed_text = self._handle_abbreviations(text)
        
        # Handle quotations to avoid splitting within quotes
        processed_text = self._handle_quotations(processed_text)
        
        # Split on sentence endings
        sentences = re.split(self.sentence_endings, processed_text)
        
        # Clean up and filter sentences
        cleaned_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence:
                # Restore abbreviations
                sentence = self._restore_abbreviations(sentence)
                # Restore quotations
                sentence = self._restore_quotations(sentence)
                
                # Filter out very short fragments unless they're complete thoughts
                if len(sentence) > 3 or self._is_complete_thought(sentence):
                    cleaned_sentences.append(sentence)
        
        return cleaned_sentences
    
    def split_paragraphs(self, text: str) -> List[str]:
        """
        Split text into paragraphs with enhanced detection
        """
        if not text or not text.strip():
            return []
        
        # Split on double line breaks
        paragraphs = re.split(self.paragraph_separator, text)
        
        # Clean and filter paragraphs
        cleaned_paragraphs = []
        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if paragraph:
                # Check if it's a real paragraph or just formatting
                if len(paragraph.split()) >= 3 or self._is_standalone_element(paragraph):
                    cleaned_paragraphs.append(paragraph)
        
        return cleaned_paragraphs
    
    def split_words(self, text: str, include_punctuation: bool = False) -> List[str]:
        """
        Split text into words with options for punctuation handling
        """
        if not text:
            return []
        
        if include_punctuation:
            # Split on whitespace only
            words = text.split()
        else:
            # Remove punctuation and split
            words = re.findall(r'\b\w+\b', text.lower())
        
        return [word for word in words if word]
    
    def split_by_semantic_units(self, text: str) -> List[Dict[str, Any]]:
        """
        Split text into semantic units (clauses, phrases) for advanced analysis
        """
        sentences = self.split_sentences(text)
        semantic_units = []
        
        for i, sentence in enumerate(sentences):
            # Analyze sentence structure
            clauses = self._identify_clauses(sentence)
            phrases = self._identify_phrases(sentence)
            
            unit = {
                'sentence_index': i,
                'full_sentence': sentence,
                'clauses': clauses,
                'phrases': phrases,
                'word_count': len(self.split_words(sentence)),
                'complexity_score': self._calculate_complexity(sentence)
            }
            
            semantic_units.append(unit)
        
        return semantic_units
    
    def chunk_text(self, text: str, max_chunk_size: int = 500, overlap: int = 50) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks for processing large documents
        """
        if len(text) <= max_chunk_size:
            return [{
                'text': text,
                'start_pos': 0,
                'end_pos': len(text),
                'chunk_index': 0,
                'word_count': len(self.split_words(text))
            }]
        
        chunks = []
        sentences = self.split_sentences(text)
        current_chunk = ""
        current_start = 0
        chunk_index = 0
        
        for sentence in sentences:
            # Check if adding this sentence would exceed the limit
            if len(current_chunk) + len(sentence) + 1 > max_chunk_size and current_chunk:
                # Save current chunk
                chunks.append({
                    'text': current_chunk.strip(),
                    'start_pos': current_start,
                    'end_pos': current_start + len(current_chunk),
                    'chunk_index': chunk_index,
                    'word_count': len(self.split_words(current_chunk))
                })
                
                # Start new chunk with overlap
                if overlap > 0 and len(current_chunk) > overlap:
                    overlap_text = current_chunk[-overlap:]
                    current_chunk = overlap_text + " " + sentence
                    current_start = current_start + len(current_chunk) - overlap - len(sentence) - 1
                else:
                    current_chunk = sentence
                    current_start = current_start + len(current_chunk)
                
                chunk_index += 1
            else:
                if current_chunk:
                    current_chunk += " " + sentence
                else:
                    current_chunk = sentence
        
        # Add final chunk
        if current_chunk:
            chunks.append({
                'text': current_chunk.strip(),
                'start_pos': current_start,
                'end_pos': current_start + len(current_chunk),
                'chunk_index': chunk_index,
                'word_count': len(self.split_words(current_chunk))
            })
        
        return chunks
    
    def extract_quotes(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract quoted text with context information
        """
        quotes = []
        
        for pattern in self.quote_patterns:
            for match in re.finditer(pattern, text):
                quote_text = match.group()
                start_pos = match.start()
                end_pos = match.end()
                
                # Get context around the quote
                context_start = max(0, start_pos - 50)
                context_end = min(len(text), end_pos + 50)
                context = text[context_start:context_end]
                
                quotes.append({
                    'quote': quote_text,
                    'start_position': start_pos,
                    'end_position': end_pos,
                    'context': context,
                    'quote_type': 'direct_speech' if '"' in quote_text else 'emphasis'
                })
        
        return quotes
    
    def analyze_text_structure(self, text: str) -> Dict[str, Any]:
        """
        Analyze the overall structure of the text
        """
        sentences = self.split_sentences(text)
        paragraphs = self.split_paragraphs(text)
        words = self.split_words(text)
        
        # Calculate various metrics
        structure_analysis = {
            'total_characters': len(text),
            'total_words': len(words),
            'total_sentences': len(sentences),
            'total_paragraphs': len(paragraphs),
            'average_words_per_sentence': len(words) / len(sentences) if sentences else 0,
            'average_sentences_per_paragraph': len(sentences) / len(paragraphs) if paragraphs else 0,
            'average_word_length': sum(len(word) for word in words) / len(words) if words else 0,
            'lexical_diversity': len(set(words)) / len(words) if words else 0,
            'sentence_length_distribution': self._analyze_sentence_lengths(sentences),
            'complexity_distribution': self._analyze_complexity_distribution(sentences),
            'punctuation_analysis': self._analyze_punctuation(text),
            'readability_indicators': self._calculate_readability_indicators(text, sentences, words)
        }
        
        return structure_analysis
    
    def _handle_abbreviations(self, text: str) -> str:
        """Handle abbreviations to prevent incorrect sentence splitting"""
        for abbrev in self.abbreviations:
            # Replace periods in abbreviations with a placeholder
            text = text.replace(abbrev, abbrev.replace('.', '<!DOT!>'))
        return text
    
    def _restore_abbreviations(self, text: str) -> str:
        """Restore abbreviations after sentence splitting"""
        return text.replace('<!DOT!>', '.')
    
    def _handle_quotations(self, text: str) -> str:
        """Handle quotations to prevent splitting within quotes"""
        quote_counter = 0
        for pattern in self.quote_patterns:
            for match in re.finditer(pattern, text):
                placeholder = f'<!QUOTE{quote_counter}!>'
                text = text.replace(match.group(), placeholder)
                quote_counter += 1
        return text
    
    def _restore_quotations(self, text: str) -> str:
        """Restore quotations after processing"""
        # This would need to store and restore actual quotes
        # Simplified implementation for now
        return re.sub(r'<!QUOTE\d+!>', '"quoted text"', text)
    
    def _is_complete_thought(self, sentence: str) -> bool:
        """Check if a short sentence fragment is a complete thought"""
        complete_patterns = [
            r'^(yes|no|maybe|perhaps|exactly|absolutely|definitely)\.?$',
            r'^(ok|okay|alright|sure|fine)\.?$',
            r'^(thanks?|thank you)\.?$',
            r'^(hello|hi|hey|goodbye|bye)\.?$'
        ]
        
        sentence_lower = sentence.lower().strip()
        return any(re.match(pattern, sentence_lower) for pattern in complete_patterns)
    
    def _is_standalone_element(self, paragraph: str) -> bool:
        """Check if a paragraph is a standalone element like a title or list item"""
        standalone_patterns = [
            r'^\d+\.',  # Numbered list
            r'^[•\-\*]',  # Bullet points
            r'^[A-Z][A-Z\s]+$',  # All caps (likely title)
            r'^Chapter \d+',  # Chapter headings
            r'^Section \d+'  # Section headings
        ]
        
        return any(re.match(pattern, paragraph.strip()) for pattern in standalone_patterns)
    
    def _identify_clauses(self, sentence: str) -> List[str]:
        """Identify clauses within a sentence"""
        # Simple clause identification based on conjunctions
        clause_separators = ['and', 'but', 'or', 'because', 'since', 'although', 'while']
        
        clauses = [sentence]  # Start with full sentence
        
        for separator in clause_separators:
            new_clauses = []
            for clause in clauses:
                if f' {separator} ' in clause.lower():
                    parts = re.split(f' {separator} ', clause, flags=re.IGNORECASE)
                    new_clauses.extend([part.strip() for part in parts if part.strip()])
                else:
                    new_clauses.append(clause)
            clauses = new_clauses
        
        return clauses
    
    def _identify_phrases(self, sentence: str) -> List[str]:
        """Identify key phrases within a sentence"""
        # Simple phrase identification based on commas and prepositions
        phrases = []
        
        # Split on commas first
        comma_parts = [part.strip() for part in sentence.split(',') if part.strip()]
        
        for part in comma_parts:
            # Further split on prepositions if the part is long
            if len(part.split()) > 5:
                prep_patterns = r'\b(in|on|at|by|for|with|from|to|of|about|through|during)\b'
                prep_parts = re.split(prep_patterns, part, flags=re.IGNORECASE)
                phrases.extend([p.strip() for p in prep_parts if p.strip() and len(p.strip()) > 2])
            else:
                phrases.append(part)
        
        return phrases
    
    def _calculate_complexity(self, sentence: str) -> float:
        """Calculate complexity score for a sentence"""
        words = self.split_words(sentence)
        word_count = len(words)
        
        # Base complexity from word count
        complexity = word_count / 20.0  # Normalize to typical sentence length
        
        # Add complexity for conjunctions and subordinating conjunctions
        for word_type, word_list in self.complexity_indicators.items():
            count = sum(1 for word in words if word.lower() in word_list)
            complexity += count * 0.2
        
        # Add complexity for punctuation
        punctuation_count = sum(1 for char in sentence if char in ',:;()-')
        complexity += punctuation_count * 0.1
        
        return min(complexity, 2.0)  # Cap at 2.0
    
    def _analyze_sentence_lengths(self, sentences: List[str]) -> Dict[str, int]:
        """Analyze distribution of sentence lengths"""
        lengths = [len(self.split_words(sentence)) for sentence in sentences]
        
        return {
            'short_sentences': sum(1 for length in lengths if length <= 10),
            'medium_sentences': sum(1 for length in lengths if 11 <= length <= 20),
            'long_sentences': sum(1 for length in lengths if length > 20),
            'average_length': sum(lengths) / len(lengths) if lengths else 0,
            'max_length': max(lengths) if lengths else 0,
            'min_length': min(lengths) if lengths else 0
        }
    
    def _analyze_complexity_distribution(self, sentences: List[str]) -> Dict[str, int]:
        """Analyze distribution of sentence complexity"""
        complexities = [self._calculate_complexity(sentence) for sentence in sentences]
        
        return {
            'simple_sentences': sum(1 for comp in complexities if comp <= 0.5),
            'moderate_sentences': sum(1 for comp in complexities if 0.5 < comp <= 1.0),
            'complex_sentences': sum(1 for comp in complexities if comp > 1.0),
            'average_complexity': sum(complexities) / len(complexities) if complexities else 0
        }
    
    def _analyze_punctuation(self, text: str) -> Dict[str, int]:
        """Analyze punctuation usage in text"""
        punctuation_counts = Counter()
        
        for char in text:
            if char in string.punctuation:
                punctuation_counts[char] += 1
        
        return dict(punctuation_counts)
    
    def _calculate_readability_indicators(self, text: str, sentences: List[str], words: List[str]) -> Dict[str, float]:
        """Calculate basic readability indicators"""
        if not sentences or not words:
            return {'flesch_reading_ease': 0.0, 'avg_syllables_per_word': 0.0}
        
        # Simple syllable counting (approximation)
        total_syllables = sum(self._count_syllables(word) for word in words)
        avg_syllables_per_word = total_syllables / len(words)
        
        # Simplified Flesch Reading Ease calculation
        avg_sentence_length = len(words) / len(sentences)
        flesch_score = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
        
        return {
            'flesch_reading_ease': max(0, min(100, flesch_score)),
            'avg_syllables_per_word': avg_syllables_per_word,
            'avg_sentence_length': avg_sentence_length
        }
    
    def _count_syllables(self, word: str) -> int:
        """Simple syllable counting approximation"""
        word = word.lower()
        vowels = 'aeiouy'
        syllable_count = 0
        previous_was_vowel = False
        
        for char in word:
            is_vowel = char in vowels
            if is_vowel and not previous_was_vowel:
                syllable_count += 1
            previous_was_vowel = is_vowel
        
        # Handle silent 'e'
        if word.endswith('e') and syllable_count > 1:
            syllable_count -= 1
        
        return max(1, syllable_count)  # Every word has at least one syllable