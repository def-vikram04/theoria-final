"""
Core bias detection logic with advanced pattern matching and contextual analysis
This module implements a comprehensive bias detection system using multiple approaches:
- Rule-based pattern matching
- Keyword analysis with context awareness
- Statistical analysis of language patterns
- Contextual understanding and intent analysis
"""
import re
import math
import statistics
from typing import Dict, List, Any, Tuple, Optional, Set
from collections import Counter, defaultdict
from dataclasses import dataclass
from enum import Enum

from app.core.bias_definitions import (
    BIAS_PATTERNS, BIAS_KEYWORDS, CONTEXTUAL_PATTERNS,
    SEVERITY_MULTIPLIERS, BIAS_CATEGORIES, INTERSECTIONAL_PATTERNS
)
from app.utils.text_splitter import TextSplitter
from app.utils.normalizer import TextNormalizer

class SensitivityLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    MAXIMUM = "maximum"

@dataclass
class BiasMatch:
    """Represents a detected bias match with detailed information"""
    pattern: str
    bias_type: str
    confidence: float
    start_position: int
    end_position: int
    context: str
    severity: str
    matched_text: str

@dataclass
class ContextualFactor:
    """Represents contextual factors that influence bias interpretation"""
    factor_type: str
    description: str
    impact_score: float
    mitigation_factor: float

class BiasDetector:
    """
    Advanced bias detection system with multiple detection methods and contextual analysis
    """
    
    def __init__(self):
        self.text_splitter = TextSplitter()
        self.normalizer = TextNormalizer()
        
        # Initialize detection thresholds for different sensitivity levels
        self.sensitivity_thresholds = {
            SensitivityLevel.LOW: 0.7,
            SensitivityLevel.MEDIUM: 0.5,
            SensitivityLevel.HIGH: 0.3,
            SensitivityLevel.MAXIMUM: 0.1
        }
        
        # Initialize pattern weights
        self.pattern_weights = {
            "explicit": 1.0,
            "implicit": 0.7,
            "subtle": 0.5,
            "contextual": 0.6
        }
        
        # Initialize bias type priorities
        self.bias_type_priorities = {
            "gender": 1.0,
            "racial": 1.0,
            "age": 0.8,
            "religious": 0.9,
            "socioeconomic": 0.7,
            "disability": 0.9,
            "sexual_orientation": 0.9,
            "political": 0.6,
            "cultural": 0.7
        }
        
        # Compile regex patterns for better performance
        self._compiled_patterns = self._compile_patterns()
        
        # Initialize statistical models
        self._initialize_statistical_models()
    
    def detect_bias(
        self, 
        text: str, 
        sensitivity_level: str = "medium",
        target_bias_types: Optional[List[str]] = None,
        context_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Main bias detection method with comprehensive analysis
        
        Args:
            text: Text to analyze
            sensitivity_level: Detection sensitivity (low, medium, high, maximum)
            target_bias_types: Specific bias types to focus on
            context_type: Context type for better analysis
            
        Returns:
            Comprehensive bias analysis results
        """
        # Normalize and preprocess text
        normalized_text = self.normalizer.normalize(text)
        sentences = self.text_splitter.split_sentences(normalized_text)
        
        # Initialize results structure
        bias_results = {
            "bias_detected": False,
            "bias_types": [],
            "confidence_score": 0.0,
            "severity_level": "none",
            "detected_patterns": [],
            "bias_matches": [],
            "suggestions": [],
            "contextual_factors": [],
            "statistical_analysis": {},
            "intersectional_bias": [],
            "confidence_breakdown": {},
            "processing_metadata": {
                "text_length": len(text),
                "sentence_count": len(sentences),
                "sensitivity_level": sensitivity_level,
                "target_bias_types": target_bias_types,
                "context_type": context_type
            }
        }
        
        # Convert sensitivity level
        sensitivity = SensitivityLevel(sensitivity_level)
        threshold = self.sensitivity_thresholds[sensitivity]
        
        # Perform multi-layered analysis
        all_matches = []
        confidence_scores = defaultdict(list)
        
        # 1. Pattern-based detection
        pattern_matches = self._detect_pattern_based_bias(
            normalized_text, sentences, target_bias_types
        )
        all_matches.extend(pattern_matches)
        
        # 2. Keyword-based detection
        keyword_matches = self._detect_keyword_based_bias(
            normalized_text, sentences, target_bias_types
        )
        all_matches.extend(keyword_matches)
        
        # 3. Contextual analysis
        contextual_matches = self._detect_contextual_bias(
            text, normalized_text, context_type
        )
        all_matches.extend(contextual_matches)
        
        # 4. Statistical analysis
        statistical_results = self._perform_statistical_analysis(
            normalized_text, sentences
        )
        bias_results["statistical_analysis"] = statistical_results
        
        # 5. Intersectional bias detection
        intersectional_results = self._detect_intersectional_bias(
            normalized_text, all_matches
        )
        bias_results["intersectional_bias"] = intersectional_results
        
        # Process all matches
        if all_matches:
            # Group matches by bias type
            bias_type_matches = defaultdict(list)
            for match in all_matches:
                bias_type_matches[match.bias_type].append(match)
                confidence_scores[match.bias_type].append(match.confidence)
            
            # Calculate overall results
            detected_bias_types = list(bias_type_matches.keys())
            
            # Apply sensitivity threshold
            filtered_bias_types = []
            for bias_type in detected_bias_types:
                avg_confidence = statistics.mean(confidence_scores[bias_type])
                if avg_confidence >= threshold:
                    filtered_bias_types.append(bias_type)
            
            if filtered_bias_types:
                bias_results["bias_detected"] = True
                bias_results["bias_types"] = filtered_bias_types
                
                # Calculate overall confidence
                all_confidences = [match.confidence for match in all_matches 
                                 if match.bias_type in filtered_bias_types]
                bias_results["confidence_score"] = self._calculate_overall_confidence(
                    all_confidences, statistical_results
                )
                
                # Determine severity
                bias_results["severity_level"] = self._determine_severity(
                    bias_results["confidence_score"], len(filtered_bias_types)
                )
                
                # Build detailed results
                bias_results["bias_matches"] = [
                    self._match_to_dict(match) for match in all_matches
                    if match.bias_type in filtered_bias_types
                ]
                
                bias_results["detected_patterns"] = list(set([
                    match.pattern for match in all_matches
                    if match.bias_type in filtered_bias_types
                ]))
                
                # Generate confidence breakdown
                bias_results["confidence_breakdown"] = {
                    bias_type: statistics.mean(confidence_scores[bias_type])
                    for bias_type in filtered_bias_types
                }
                
                # Analyze contextual factors
                bias_results["contextual_factors"] = self._analyze_contextual_factors(
                    text, all_matches, context_type
                )
                
                # Generate suggestions
                bias_results["suggestions"] = self._generate_comprehensive_suggestions(
                    filtered_bias_types, all_matches, statistical_results
                )
        
        return bias_results
    
    def _detect_pattern_based_bias(
        self, 
        normalized_text: str, 
        sentences: List[str],
        target_bias_types: Optional[List[str]] = None
    ) -> List[BiasMatch]:
        """Detect bias using regex patterns"""
        matches = []
        
        bias_types_to_check = target_bias_types or BIAS_PATTERNS.keys()
        
        for bias_type in bias_types_to_check:
            if bias_type not in BIAS_PATTERNS:
                continue
                
            patterns = BIAS_PATTERNS[bias_type]
            
            for pattern_info in patterns:
                if isinstance(pattern_info, dict):
                    pattern = pattern_info["pattern"]
                    weight = pattern_info.get("weight", 1.0)
                    severity = pattern_info.get("severity", "medium")
                else:
                    pattern = pattern_info
                    weight = 1.0
                    severity = "medium"
                
                # Search for pattern matches
                for match in re.finditer(pattern, normalized_text, re.IGNORECASE):
                    start_pos = match.start()
                    end_pos = match.end()
                    matched_text = match.group()
                    
                    # Get context around the match
                    context_start = max(0, start_pos - 50)
                    context_end = min(len(normalized_text), end_pos + 50)
                    context = normalized_text[context_start:context_end]
                    
                    # Calculate confidence based on pattern strength and context
                    base_confidence = 0.6 * weight
                    context_modifier = self._analyze_pattern_context(context, bias_type)
                    confidence = min(base_confidence * context_modifier, 1.0)
                    
                    if confidence > 0.1:  # Minimum threshold
                        bias_match = BiasMatch(
                            pattern=pattern,
                            bias_type=bias_type,
                            confidence=confidence,
                            start_position=start_pos,
                            end_position=end_pos,
                            context=context,
                            severity=severity,
                            matched_text=matched_text
                        )
                        matches.append(bias_match)
        
        return matches
    
    def _detect_keyword_based_bias(
        self, 
        normalized_text: str, 
        sentences: List[str],
        target_bias_types: Optional[List[str]] = None
    ) -> List[BiasMatch]:
        """Detect bias using keyword analysis with context awareness"""
        matches = []
        
        bias_types_to_check = target_bias_types or BIAS_KEYWORDS.keys()
        
        for bias_type in bias_types_to_check:
            if bias_type not in BIAS_KEYWORDS:
                continue
                
            keywords = BIAS_KEYWORDS[bias_type]
            
            for keyword_info in keywords:
                if isinstance(keyword_info, dict):
                    keyword = keyword_info["keyword"]
                    weight = keyword_info.get("weight", 1.0)
                    context_required = keyword_info.get("context_required", False)
                else:
                    keyword = keyword_info
                    weight = 1.0
                    context_required = False
                
                # Find keyword occurrences
                keyword_pattern = r'\b' + re.escape(keyword.lower()) + r'\b'
                
                for match in re.finditer(keyword_pattern, normalized_text, re.IGNORECASE):
                    start_pos = match.start()
                    end_pos = match.end()
                    matched_text = match.group()
                    
                    # Get surrounding context
                    context_start = max(0, start_pos - 100)
                    context_end = min(len(normalized_text), end_pos + 100)
                    context = normalized_text[context_start:context_end]
                    
                    # Analyze context for bias indicators
                    context_score = self._analyze_keyword_context(
                        context, keyword, bias_type
                    )
                    
                    if context_required and context_score < 0.3:
                        continue
                    
                    # Calculate confidence
                    base_confidence = 0.4 * weight
                    confidence = min(base_confidence * (1 + context_score), 1.0)
                    
                    if confidence > 0.1:
                        bias_match = BiasMatch(
                            pattern=f"keyword: {keyword}",
                            bias_type=bias_type,
                            confidence=confidence,
                            start_position=start_pos,
                            end_position=end_pos,
                            context=context,
                            severity=self._determine_keyword_severity(keyword, context_score),
                            matched_text=matched_text
                        )
                        matches.append(bias_match)
        
        return matches
    
    def _detect_contextual_bias(
        self, 
        original_text: str, 
        normalized_text: str,
        context_type: Optional[str] = None
    ) -> List[BiasMatch]:
        """Detect bias using contextual analysis"""
        matches = []
        
        # Analyze sentence structure and implicit bias
        sentences = self.text_splitter.split_sentences(normalized_text)
        
        for i, sentence in enumerate(sentences):
            # Check for implicit bias patterns
            implicit_matches = self._detect_implicit_bias(sentence, i)
            matches.extend(implicit_matches)
            
            # Check for microaggressions
            microaggression_matches = self._detect_microaggressions(sentence, i)
            matches.extend(microaggression_matches)
            
            # Check for assumption-based bias
            assumption_matches = self._detect_assumption_bias(sentence, i)
            matches.extend(assumption_matches)
        
        # Context-specific analysis
        if context_type:
            context_matches = self._analyze_context_specific_bias(
                normalized_text, context_type
            )
            matches.extend(context_matches)
        
        return matches
    
    def _detect_implicit_bias(self, sentence: str, sentence_index: int) -> List[BiasMatch]:
        """Detect implicit bias in sentence structure"""
        matches = []
        
        # Check for qualifying language that might indicate bias
        qualifying_patterns = [
            (r'\b(surprisingly?|unexpectedly?)\s+(\w+)\b', 'implicit_surprise'),
            (r'\b(articulate|well-spoken)\s+for\s+', 'backhanded_compliment'),
            (r'\b(one of the good ones?)\b', 'tokenism'),
            (r'\b(not like other)\s+(\w+)\b', 'othering'),
            (r'\b(pretty\s+\w+\s+for\s+a)\b', 'qualified_compliment')
        ]
        
        for pattern, bias_subtype in qualifying_patterns:
            for match in re.finditer(pattern, sentence, re.IGNORECASE):
                bias_match = BiasMatch(
                    pattern=f"implicit_{bias_subtype}",
                    bias_type="implicit",
                    confidence=0.6,
                    start_position=match.start(),
                    end_position=match.end(),
                    context=sentence,
                    severity="medium",
                    matched_text=match.group()
                )
                matches.append(bias_match)
        
        return matches
    
    def _detect_microaggressions(self, sentence: str, sentence_index: int) -> List[BiasMatch]:
        """Detect microaggressions in language"""
        matches = []
        
        microaggression_patterns = {
            "racial": [
                r'\b(where are you really from)\b',
                r'\b(you speak english so well)\b',
                r'\b(what are you)\b',
                r'\b(you don\'t look like)\b'
            ],
            "gender": [
                r'\b(you\'re pretty strong for a girl)\b',
                r'\b(that\'s not very ladylike)\b',
                r'\b(boys will be boys)\b'
            ],
            "age": [
                r'\b(you\'re so mature for your age)\b',
                r'\b(back in my day)\b',
                r'\b(kids these days)\b'
            ]
        }
        
        for bias_type, patterns in microaggression_patterns.items():
            for pattern in patterns:
                for match in re.finditer(pattern, sentence, re.IGNORECASE):
                    bias_match = BiasMatch(
                        pattern=f"microaggression_{pattern}",
                        bias_type=bias_type,
                        confidence=0.7,
                        start_position=match.start(),
                        end_position=match.end(),
                        context=sentence,
                        severity="medium",
                        matched_text=match.group()
                    )
                    matches.append(bias_match)
        
        return matches
    
    def _detect_assumption_bias(self, sentence: str, sentence_index: int) -> List[BiasMatch]:
        """Detect assumption-based bias"""
        matches = []
        
        # Check for assumptions about groups
        assumption_patterns = [
            (r'\b(all|most|every)\s+(\w+)\s+(are|do|have|think)\b', 'generalization'),
            (r'\b(typical)\s+(\w+)\s+(behavior|attitude)\b', 'stereotyping'),
            (r'\b(naturally|obviously|clearly)\s+(\w+)\b', 'assumed_truth')
        ]
        
        for pattern, assumption_type in assumption_patterns:
            for match in re.finditer(pattern, sentence, re.IGNORECASE):
                # Analyze if this is about a demographic group
                context_words = sentence.lower().split()
                demographic_indicators = [
                    'women', 'men', 'girls', 'boys', 'people', 'folks',
                    'millennials', 'boomers', 'generation', 'race', 'religion'
                ]
                
                if any(indicator in context_words for indicator in demographic_indicators):
                    bias_match = BiasMatch(
                        pattern=f"assumption_{assumption_type}",
                        bias_type="assumption",
                        confidence=0.5,
                        start_position=match.start(),
                        end_position=match.end(),
                        context=sentence,
                        severity="low",
                        matched_text=match.group()
                    )
                    matches.append(bias_match)
        
        return matches
    
    def _perform_statistical_analysis(
        self, 
        normalized_text: str, 
        sentences: List[str]
    ) -> Dict[str, Any]:
        """Perform statistical analysis of language patterns"""
        
        # Word frequency analysis
        words = self.text_splitter.split_words(normalized_text)
        word_freq = Counter(words)
        
        # Pronoun analysis
        pronouns = {
            'masculine': ['he', 'him', 'his', 'himself'],
            'feminine': ['she', 'her', 'hers', 'herself'],
            'neutral': ['they', 'them', 'their', 'themselves']
        }
        
        pronoun_counts = {}
        for category, pronoun_list in pronouns.items():
            count = sum(word_freq.get(pronoun, 0) for pronoun in pronoun_list)
            pronoun_counts[category] = count
        
        # Sentiment indicators
        positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful']
        negative_words = ['bad', 'terrible', 'awful', 'horrible', 'disgusting']
        
        positive_count = sum(word_freq.get(word, 0) for word in positive_words)
        negative_count = sum(word_freq.get(word, 0) for word in negative_words)
        
        # Language complexity
        avg_sentence_length = statistics.mean([len(s.split()) for s in sentences]) if sentences else 0
        unique_words = len(set(words))
        lexical_diversity = unique_words / len(words) if words else 0
        
        return {
            "word_count": len(words),
            "unique_words": unique_words,
            "lexical_diversity": lexical_diversity,
            "average_sentence_length": avg_sentence_length,
            "pronoun_distribution": pronoun_counts,
            "sentiment_indicators": {
                "positive_words": positive_count,
                "negative_words": negative_count,
                "sentiment_ratio": positive_count / max(negative_count, 1)
            },
            "most_common_words": dict(word_freq.most_common(10))
        }
    
    def _detect_intersectional_bias(
        self, 
        normalized_text: str, 
        existing_matches: List[BiasMatch]
    ) -> List[Dict[str, Any]]:
        """Detect intersectional bias (multiple bias types affecting the same group)"""
        intersectional_results = []
        
        # Group matches by proximity
        proximity_threshold = 100  # characters
        
        for i, match1 in enumerate(existing_matches):
            for j, match2 in enumerate(existing_matches[i+1:], i+1):
                # Check if matches are close to each other
                distance = abs(match1.start_position - match2.start_position)
                
                if distance <= proximity_threshold and match1.bias_type != match2.bias_type:
                    # Potential intersectional bias
                    intersectional_result = {
                        "bias_types": [match1.bias_type, match2.bias_type],
                        "confidence": (match1.confidence + match2.confidence) / 2,
                        "description": f"Intersectional bias involving {match1.bias_type} and {match2.bias_type}",
                        "context": normalized_text[
                            max(0, min(match1.start_position, match2.start_position) - 50):
                            min(len(normalized_text), max(match1.end_position, match2.end_position) + 50)
                        ],
                        "severity": "high" if (match1.confidence + match2.confidence) / 2 > 0.7 else "medium"
                    }
                    intersectional_results.append(intersectional_result)
        
        return intersectional_results
    
    def _analyze_pattern_context(self, context: str, bias_type: str) -> float:
        """Analyze context around a pattern match to adjust confidence"""
        context_lower = context.lower()
        
        # Positive context indicators (reduce bias likelihood)
        positive_indicators = [
            'not', 'never', 'don\'t', 'doesn\'t', 'isn\'t', 'aren\'t',
            'question', 'ask', 'wonder', 'curious', 'example', 'quote'
        ]
        
        # Negative context indicators (increase bias likelihood)
        negative_indicators = [
            'always', 'all', 'every', 'typical', 'naturally', 'obviously',
            'clearly', 'definitely', 'certainly', 'fact', 'truth'
        ]
        
        positive_count = sum(1 for indicator in positive_indicators if indicator in context_lower)
        negative_count = sum(1 for indicator in negative_indicators if indicator in context_lower)
        
        # Calculate context modifier
        if positive_count > negative_count:
            return max(0.3, 1.0 - (positive_count - negative_count) * 0.2)
        elif negative_count > positive_count:
            return min(1.5, 1.0 + (negative_count - positive_count) * 0.2)
        else:
            return 1.0
    
    def _analyze_keyword_context(self, context: str, keyword: str, bias_type: str) -> float:
        """Analyze context around a keyword to determine bias likelihood"""
        context_lower = context.lower()
        keyword_lower = keyword.lower()
        
        # Find keyword position in context
        keyword_pos = context_lower.find(keyword_lower)
        if keyword_pos == -1:
            return 0.0
        
        # Analyze surrounding words
        before_context = context_lower[:keyword_pos].split()[-5:]  # 5 words before
        after_context = context_lower[keyword_pos + len(keyword):].split()[:5]  # 5 words after
        
        # Context scoring based on bias type
        bias_indicators = {
            'gender': ['naturally', 'typically', 'always', 'never', 'better', 'worse'],
            'racial': ['all', 'most', 'typical', 'naturally', 'obviously'],
            'age': ['always', 'never', 'typical', 'generation', 'these days'],
            'religious': ['all', 'most', 'typical', 'fanatic', 'extreme']
        }
        
        indicators = bias_indicators.get(bias_type, [])
        surrounding_words = before_context + after_context
        
        indicator_count = sum(1 for word in surrounding_words if word in indicators)
        
        return min(1.0, indicator_count * 0.3)
    
    def _determine_keyword_severity(self, keyword: str, context_score: float) -> str:
        """Determine severity level for keyword-based bias"""
        if context_score > 0.7:
            return "high"
        elif context_score > 0.4:
            return "medium"
        else:
            return "low"
    
    def _analyze_context_specific_bias(
        self, 
        normalized_text: str, 
        context_type: str
    ) -> List[BiasMatch]:
        """Analyze bias specific to context type (professional, academic, etc.)"""
        matches = []
        
        context_patterns = {
            'professional': {
                'patterns': [
                    r'\b(cultural fit)\b',
                    r'\b(team player)\b',
                    r'\b(aggressive|pushy)\b.*\b(woman|female)\b',
                    r'\b(emotional|hysterical)\b'
                ],
                'bias_type': 'professional_bias'
            },
            'academic': {
                'patterns': [
                    r'\b(naturally gifted)\b',
                    r'\b(not college material)\b',
                    r'\b(affirmative action)\b'
                ],
                'bias_type': 'academic_bias'
            }
        }
        
        if context_type in context_patterns:
            patterns = context_patterns[context_type]['patterns']
            bias_type = context_patterns[context_type]['bias_type']
            
            for pattern in patterns:
                for match in re.finditer(pattern, normalized_text, re.IGNORECASE):
                    bias_match = BiasMatch(
                        pattern=f"context_{pattern}",
                        bias_type=bias_type,
                        confidence=0.6,
                        start_position=match.start(),
                        end_position=match.end(),
                        context=normalized_text[max(0, match.start()-50):match.end()+50],
                        severity="medium",
                        matched_text=match.group()
                    )
                    matches.append(bias_match)
        
        return matches
    
    def _calculate_overall_confidence(
        self, 
        confidences: List[float], 
        statistical_results: Dict[str, Any]
    ) -> float:
        """Calculate overall confidence score"""
        if not confidences:
            return 0.0
        
        # Base confidence from individual matches
        base_confidence = statistics.mean(confidences)
        
        # Adjust based on statistical indicators
        pronoun_dist = statistical_results.get("pronoun_distribution", {})
        total_pronouns = sum(pronoun_dist.values())
        
        if total_pronouns > 0:
            # Check for pronoun imbalance
            masculine = pronoun_dist.get("masculine", 0)
            feminine = pronoun_dist.get("feminine", 0)
            
            if masculine > 0 or feminine > 0:
                imbalance_ratio = abs(masculine - feminine) / (masculine + feminine)
                if imbalance_ratio > 0.8:  # Significant imbalance
                    base_confidence *= 1.1
        
        # Adjust based on sentiment
        sentiment = statistical_results.get("sentiment_indicators", {})
        sentiment_ratio = sentiment.get("sentiment_ratio", 1.0)
        
        if sentiment_ratio < 0.5:  # More negative than positive
            base_confidence *= 1.05
        
        return min(base_confidence, 1.0)
    
    def _determine_severity(self, confidence_score: float, bias_type_count: int) -> str:
        """Determine overall severity level"""
        severity_score = confidence_score * (1 + bias_type_count * 0.1)
        
        if severity_score >= 0.8:
            return "high"
        elif severity_score >= 0.6:
            return "medium"
        elif severity_score >= 0.3:
            return "low"
        else:
            return "minimal"
    
    def _analyze_contextual_factors(
        self, 
        text: str, 
        matches: List[BiasMatch],
        context_type: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Analyze contextual factors that influence bias interpretation"""
        factors = []
        
        # Check for quotes or reported speech
        if '"' in text or "'" in text:
            factors.append({
                "factor": "quoted_content",
                "description": "Text contains quoted content which may not represent author's views",
                "impact": "reduces_bias_attribution",
                "mitigation_factor": 0.8
            })
        
        # Check for questions
        if '?' in text:
            question_count = text.count('?')
            factors.append({
                "factor": "interrogative_content",
                "description": f"Text contains {question_count} questions which may indicate inquiry rather than assertion",
                "impact": "reduces_bias_attribution",
                "mitigation_factor": max(0.7, 1.0 - question_count * 0.1)
            })
        
        # Check for conditional language
        conditional_words = ['if', 'might', 'could', 'perhaps', 'maybe', 'possibly']
        conditional_count = sum(1 for word in conditional_words if word in text.lower())
        
        if conditional_count > 0:
            factors.append({
                "factor": "conditional_language",
                "description": "Text uses conditional language indicating uncertainty",
                "impact": "reduces_bias_attribution",
                "mitigation_factor": max(0.8, 1.0 - conditional_count * 0.05)
            })
        
        # Context-specific factors
        if context_type == "academic":
            factors.append({
                "factor": "academic_context",
                "description": "Academic context may involve discussion of sensitive topics for educational purposes",
                "impact": "contextual_consideration",
                "mitigation_factor": 0.9
            })
        
        return factors
    
    def _generate_comprehensive_suggestions(
        self, 
        bias_types: List[str], 
        matches: List[BiasMatch],
        statistical_results: Dict[str, Any]
    ) -> List[str]:
        """Generate comprehensive suggestions for bias reduction"""
        suggestions = []
        
        # Type-specific suggestions
        type_suggestions = {
            "gender": [
                "Use gender-neutral language when possible",
                "Avoid assumptions about gender roles and capabilities",
                "Consider using 'they/them' pronouns when gender is unknown"
            ],
            "racial": [
                "Avoid generalizations about racial or ethnic groups",
                "Focus on individual characteristics rather than group assumptions",
                "Be mindful of coded language that may perpetuate stereotypes"
            ],
            "age": [
                "Avoid age-related assumptions about capabilities or preferences",
                "Focus on relevant qualifications rather than generational labels",
                "Consider the diversity within age groups"
            ],
            "religious": [
                "Respect religious diversity and avoid stereotypes",
                "Use inclusive language that doesn't assume religious beliefs",
                "Avoid conflating religious practice with personal character"
            ]
        }
        
        for bias_type in bias_types:
            if bias_type in type_suggestions:
                suggestions.extend(type_suggestions[bias_type])
        
        # Pattern-specific suggestions
        pattern_types = set(match.pattern.split('_')[0] for match in matches)
        
        if 'implicit' in pattern_types:
            suggestions.append("Review language for implicit assumptions or backhanded compliments")
        
        if 'microaggression' in pattern_types:
            suggestions.append("Consider how seemingly innocent comments might impact others")
        
        if 'assumption' in pattern_types:
            suggestions.append("Replace generalizations with specific, evidence-based statements")
        
        # Statistical-based suggestions
        pronoun_dist = statistical_results.get("pronoun_distribution", {})
        total_pronouns = sum(pronoun_dist.values())
        
        if total_pronouns > 0:
            masculine = pronoun_dist.get("masculine", 0)
            feminine = pronoun_dist.get("feminine", 0)
            
            if masculine > feminine * 2:
                suggestions.append("Consider more balanced use of pronouns or gender-neutral alternatives")
            elif feminine > masculine * 2:
                suggestions.append("Consider more balanced use of pronouns or gender-neutral alternatives")
        
        # Remove duplicates and return
        return list(set(suggestions))
    
    def _match_to_dict(self, match: BiasMatch) -> Dict[str, Any]:
        """Convert BiasMatch to dictionary for JSON serialization"""
        return {
            "pattern": match.pattern,
            "bias_type": match.bias_type,
            "confidence": match.confidence,
            "start_position": match.start_position,
            "end_position": match.end_position,
            "context": match.context,
            "severity": match.severity,
            "matched_text": match.matched_text
        }
    
    def _compile_patterns(self) -> Dict[str, List[re.Pattern]]:
        """Compile regex patterns for better performance"""
        compiled = {}
        
        for bias_type, patterns in BIAS_PATTERNS.items():
            compiled[bias_type] = []
            for pattern in patterns:
                if isinstance(pattern, dict):
                    compiled[bias_type].append(re.compile(pattern["pattern"], re.IGNORECASE))
                else:
                    compiled[bias_type].append(re.compile(pattern, re.IGNORECASE))
        
        return compiled
    
    def _initialize_statistical_models(self):
        """Initialize statistical models for bias detection"""
        # This would typically load pre-trained models
        # For now, we'll use rule-based statistical analysis
        self.statistical_models = {
            "pronoun_bias_threshold": 0.8,
            "sentiment_bias_threshold": 0.3,
            "lexical_diversity_threshold": 0.5
        }