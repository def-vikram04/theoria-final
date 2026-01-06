"""
Advanced reasoning engine for bias detection with multi-layered analysis
"""
from typing import Dict, List, Any, Tuple, Optional, Set
import json
import statistics
import re
from collections import defaultdict, Counter
from dataclasses import dataclass
from enum import Enum

from app.core.bias_definitions import BIAS_CATEGORIES

class ConfidenceLevel(Enum):
    VERY_LOW = "very_low"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

@dataclass
class AnalysisResult:
    bias_detected: bool
    confidence_score: float
    bias_types: List[str]
    evidence: List[str]
    reasoning: str

class ReasoningEngine:
    def __init__(self):
        self.confidence_threshold = 0.5
        self.severity_weights = {
            "minimal": 0.2,
            "low": 0.4,
            "medium": 0.6,
            "high": 0.8,
            "very_high": 1.0
        }
        
        # Context-specific multipliers
        self.context_multipliers = {
            "professional": 1.3,
            "educational": 1.2,
            "healthcare": 1.4,
            "legal": 1.5,
            "social": 1.0,
            "entertainment": 0.8,
            "academic": 1.1
        }
        
        # Intent indicators
        self.intentional_indicators = [
            "obviously", "clearly", "naturally", "typical", "always", "never",
            "all", "every", "none", "definitely", "certainly"
        ]
        
        self.mitigating_indicators = [
            "maybe", "perhaps", "might", "could", "possibly", "sometimes",
            "often", "usually", "generally", "tends to"
        ]
    
    def analyze_context(self, text: str, detected_patterns: List[str]) -> Dict[str, Any]:
        """
        Perform comprehensive contextual analysis of detected bias patterns
        """
        context_analysis = {
            "context_type": self._determine_context_type(text),
            "intent_analysis": self._analyze_intent(text, detected_patterns),
            "severity_assessment": self._assess_severity(detected_patterns),
            "contextual_factors": self._identify_contextual_factors(text),
            "linguistic_analysis": self._analyze_linguistic_patterns(text),
            "emotional_tone": self._analyze_emotional_tone(text),
            "power_dynamics": self._analyze_power_dynamics(text),
            "historical_context": self._analyze_historical_context(text)
        }
        
        return context_analysis
    
    def _determine_context_type(self, text: str) -> str:
        """
        Determine the type of content being analyzed with enhanced detection
        """
        text_lower = text.lower()
        
        # Professional context indicators
        professional_terms = ["job", "position", "candidate", "hire", "employee", "workplace", 
                             "interview", "resume", "promotion", "performance", "team", "manager"]
        
        # Educational context indicators
        educational_terms = ["student", "school", "college", "university", "grade", "class",
                           "teacher", "professor", "academic", "study", "learn", "education"]
        
        # Healthcare context indicators
        healthcare_terms = ["patient", "doctor", "hospital", "medical", "treatment", "diagnosis",
                          "health", "medicine", "clinic", "nurse", "therapy"]
        
        # Legal context indicators
        legal_terms = ["court", "judge", "lawyer", "legal", "law", "case", "trial", "justice",
                      "attorney", "defendant", "plaintiff", "verdict"]
        
        # Media/journalistic context indicators
        media_terms = ["news", "report", "article", "journalist", "media", "press", "story",
                      "coverage", "interview", "broadcast"]
        
        # Social context indicators
        social_terms = ["friend", "family", "relationship", "dating", "social", "community",
                       "neighbor", "party", "gathering"]
        
        context_scores = {
            "professional": sum(1 for term in professional_terms if term in text_lower),
            "educational": sum(1 for term in educational_terms if term in text_lower),
            "healthcare": sum(1 for term in healthcare_terms if term in text_lower),
            "legal": sum(1 for term in legal_terms if term in text_lower),
            "journalistic": sum(1 for term in media_terms if term in text_lower),
            "social": sum(1 for term in social_terms if term in text_lower)
        }
        
        # Return context with highest score, or "general" if no clear context
        max_context = max(context_scores, key=context_scores.get)
        return max_context if context_scores[max_context] > 0 else "general"
    
    def _analyze_intent(self, text: str, patterns: List[str]) -> Dict[str, Any]:
        """
        Analyze the likely intent behind potentially biased language
        """
        text_lower = text.lower()
        
        # Count intentional vs mitigating indicators
        intentional_count = sum(1 for indicator in self.intentional_indicators 
                               if indicator in text_lower)
        mitigating_count = sum(1 for indicator in self.mitigating_indicators 
                              if indicator in text_lower)
        
        # Analyze question vs statement patterns
        question_count = text.count('?')
        exclamation_count = text.count('!')
        
        # Check for qualifying language
        qualifying_phrases = ["i think", "in my opinion", "it seems", "i believe", "maybe"]
        qualifying_count = sum(1 for phrase in qualifying_phrases if phrase in text_lower)
        
        # Calculate intent probability
        intent_score = (intentional_count * 0.3 + exclamation_count * 0.2 - 
                       mitigating_count * 0.2 - qualifying_count * 0.1 - 
                       question_count * 0.1)
        
        intent_analysis = {
            "likely_intentional": intent_score > 0.5,
            "confidence": min(abs(intent_score), 1.0),
            "reasoning": self._generate_intent_reasoning(intentional_count, mitigating_count, 
                                                       question_count, qualifying_count),
            "intent_indicators": {
                "absolute_statements": intentional_count,
                "mitigating_language": mitigating_count,
                "questions": question_count,
                "qualifying_phrases": qualifying_count
            }
        }
        
        return intent_analysis
    
    def _generate_intent_reasoning(self, intentional: int, mitigating: int, 
                                 questions: int, qualifying: int) -> str:
        """Generate reasoning for intent analysis"""
        reasons = []
        
        if intentional > 2:
            reasons.append("Multiple absolute statements suggest intentional bias")
        if mitigating > 1:
            reasons.append("Mitigating language suggests uncertainty or hedging")
        if questions > 0:
            reasons.append("Questions may indicate inquiry rather than assertion")
        if qualifying > 0:
            reasons.append("Qualifying phrases suggest personal opinion rather than fact")
        
        return "; ".join(reasons) if reasons else "No clear intent indicators detected"
    
    def _assess_severity(self, patterns: List[str]) -> str:
        """
        Assess the severity of detected bias with enhanced criteria
        """
        if not patterns:
            return "minimal"
        
        pattern_count = len(patterns)
        
        # Check for high-severity patterns
        high_severity_indicators = ["all", "never", "always", "every", "none", "hate", "disgusting"]
        high_severity_count = sum(1 for pattern in patterns 
                                 for indicator in high_severity_indicators 
                                 if indicator in pattern.lower())
        
        if high_severity_count > 0 or pattern_count >= 5:
            return "very_high"
        elif pattern_count >= 3:
            return "high"
        elif pattern_count >= 2:
            return "medium"
        elif pattern_count >= 1:
            return "low"
        else:
            return "minimal"
    
    def _identify_contextual_factors(self, text: str) -> List[Dict[str, Any]]:
        """
        Identify contextual factors that might influence bias interpretation
        """
        factors = []
        text_lower = text.lower()
        
        # Quote detection
        if '"' in text or "'" in text:
            factors.append({
                "factor": "quoted_content",
                "description": "Contains quoted material",
                "impact": "may_reduce_attribution",
                "weight": 0.8
            })
        
        # Question detection
        question_count = text.count('?')
        if question_count > 0:
            factors.append({
                "factor": "interrogative",
                "description": f"Contains {question_count} questions",
                "impact": "suggests_inquiry",
                "weight": 0.7
            })
        
        # Conditional language
        conditional_words = ["if", "when", "unless", "suppose", "imagine"]
        conditional_count = sum(1 for word in conditional_words if word in text_lower)
        if conditional_count > 0:
            factors.append({
                "factor": "conditional_language",
                "description": "Uses conditional or hypothetical language",
                "impact": "reduces_certainty",
                "weight": 0.8
            })
        
        # Emotional language
        emotional_words = ["angry", "frustrated", "upset", "happy", "excited", "sad"]
        emotional_count = sum(1 for word in emotional_words if word in text_lower)
        if emotional_count > 0:
            factors.append({
                "factor": "emotional_content",
                "description": "Contains emotional language",
                "impact": "may_indicate_personal_experience",
                "weight": 1.1
            })
        
        # Length factor
        word_count = len(text.split())
        if word_count > 200:
            factors.append({
                "factor": "long_form_content",
                "description": "Extended text with multiple ideas",
                "impact": "requires_careful_analysis",
                "weight": 1.0
            })
        
        return factors
    
    def _analyze_linguistic_patterns(self, text: str) -> Dict[str, Any]:
        """Analyze linguistic patterns that may indicate bias"""
        words = text.lower().split()
        
        # Pronoun analysis
        pronouns = {
            "masculine": ["he", "him", "his"],
            "feminine": ["she", "her", "hers"],
            "neutral": ["they", "them", "their"]
        }
        
        pronoun_counts = {}
        for category, pronoun_list in pronouns.items():
            count = sum(1 for word in words if word in pronoun_list)
            pronoun_counts[category] = count
        
        # Adjective intensity analysis
        intensifiers = ["very", "extremely", "incredibly", "absolutely", "completely"]
        intensifier_count = sum(1 for word in words if word in intensifiers)
        
        # Generalization patterns
        generalizations = ["all", "every", "always", "never", "none", "most", "many"]
        generalization_count = sum(1 for word in words if word in generalizations)
        
        return {
            "pronoun_distribution": pronoun_counts,
            "intensifier_usage": intensifier_count,
            "generalization_frequency": generalization_count,
            "average_word_length": statistics.mean([len(word) for word in words]) if words else 0,
            "sentence_complexity": len([s for s in text.split('.') if len(s.split()) > 15])
        }
    
    def _analyze_emotional_tone(self, text: str) -> Dict[str, Any]:
        """Analyze emotional tone of the text"""
        text_lower = text.lower()
        
        positive_words = ["good", "great", "excellent", "wonderful", "amazing", "fantastic"]
        negative_words = ["bad", "terrible", "awful", "horrible", "disgusting", "hate"]
        neutral_words = ["okay", "fine", "average", "normal", "typical", "standard"]
        
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        neutral_count = sum(1 for word in neutral_words if word in text_lower)
        
        total_emotional = positive_count + negative_count + neutral_count
        
        if total_emotional == 0:
            sentiment = "neutral"
            intensity = 0.0
        else:
            if negative_count > positive_count:
                sentiment = "negative"
                intensity = negative_count / total_emotional
            elif positive_count > negative_count:
                sentiment = "positive"
                intensity = positive_count / total_emotional
            else:
                sentiment = "mixed"
                intensity = 0.5
        
        return {
            "overall_sentiment": sentiment,
            "emotional_intensity": intensity,
            "positive_indicators": positive_count,
            "negative_indicators": negative_count,
            "neutral_indicators": neutral_count
        }
    
    def _analyze_power_dynamics(self, text: str) -> Dict[str, Any]:
        """Analyze power dynamics implied in the text"""
        text_lower = text.lower()
        
        authority_words = ["boss", "manager", "leader", "supervisor", "director", "executive"]
        subordinate_words = ["employee", "worker", "staff", "assistant", "intern", "trainee"]
        
        authority_count = sum(1 for word in authority_words if word in text_lower)
        subordinate_count = sum(1 for word in subordinate_words if word in text_lower)
        
        # Check for hierarchical language
        hierarchical_phrases = ["in charge", "reports to", "works under", "answers to"]
        hierarchical_count = sum(1 for phrase in hierarchical_phrases if phrase in text_lower)
        
        return {
            "authority_references": authority_count,
            "subordinate_references": subordinate_count,
            "hierarchical_language": hierarchical_count,
            "power_imbalance_detected": authority_count > 0 or hierarchical_count > 0
        }
    
    def _analyze_historical_context(self, text: str) -> Dict[str, Any]:
        """Analyze historical context references"""
        text_lower = text.lower()
        
        historical_periods = ["slavery", "segregation", "civil rights", "women's rights", 
                            "suffrage", "discrimination", "jim crow", "apartheid"]
        
        historical_count = sum(1 for period in historical_periods if period in text_lower)
        
        temporal_references = ["back then", "in the past", "historically", "traditionally",
                             "used to be", "old days", "previous generation"]
        
        temporal_count = sum(1 for ref in temporal_references if ref in text_lower)
        
        return {
            "historical_references": historical_count,
            "temporal_language": temporal_count,
            "historical_context_present": historical_count > 0 or temporal_count > 0
        }
    
    def synthesize_results(self, rule_based_results: Dict, llm_results: Dict) -> Dict[str, Any]:
        """
        Synthesize results from rule-based and LLM analysis with enhanced logic
        """
        synthesized = {
            "final_bias_detected": False,
            "confidence_score": 0.0,
            "bias_types": [],
            "reasoning": "",
            "method_agreement": False,
            "synthesis_details": {},
            "recommendation": "",
            "uncertainty_factors": []
        }
        
        # Extract results
        rule_bias = rule_based_results.get("bias_detected", False)
        llm_bias = llm_results.get("bias_detected", False)
        rule_confidence = rule_based_results.get("confidence_score", 0.0)
        llm_confidence = llm_results.get("confidence_score", 0.0)
        
        # Check method agreement
        synthesized["method_agreement"] = rule_bias == llm_bias
        
        # Synthesize confidence scores
        if synthesized["method_agreement"]:
            # Both methods agree - boost confidence
            base_confidence = (rule_confidence + llm_confidence) / 2
            agreement_boost = 0.2
            synthesized["confidence_score"] = min(base_confidence + agreement_boost, 1.0)
            synthesized["final_bias_detected"] = rule_bias
        else:
            # Methods disagree - analyze disagreement
            confidence_diff = abs(rule_confidence - llm_confidence)
            
            if confidence_diff > 0.5:
                # High disagreement - lower confidence significantly
                synthesized["confidence_score"] = (rule_confidence + llm_confidence) / 2 * 0.6
                synthesized["uncertainty_factors"].append("High disagreement between methods")
            else:
                # Moderate disagreement - slight confidence reduction
                synthesized["confidence_score"] = (rule_confidence + llm_confidence) / 2 * 0.8
                synthesized["uncertainty_factors"].append("Moderate disagreement between methods")
            
            # Use higher confidence method for final decision
            if rule_confidence > llm_confidence:
                synthesized["final_bias_detected"] = rule_bias
            else:
                synthesized["final_bias_detected"] = llm_bias
        
        # Combine bias types
        rule_types = set(rule_based_results.get("bias_types", []))
        llm_types = set(llm_results.get("bias_types", []))
        
        # Prioritize types found by both methods
        common_types = rule_types.intersection(llm_types)
        unique_rule_types = rule_types - llm_types
        unique_llm_types = llm_types - rule_types
        
        synthesized["bias_types"] = list(common_types) + list(unique_rule_types) + list(unique_llm_types)
        
        # Generate detailed reasoning
        synthesized["reasoning"] = self._generate_synthesis_reasoning(
            rule_bias, llm_bias, rule_confidence, llm_confidence, 
            common_types, unique_rule_types, unique_llm_types
        )
        
        # Add synthesis details
        synthesized["synthesis_details"] = {
            "rule_based_confidence": rule_confidence,
            "llm_confidence": llm_confidence,
            "agreement_level": "high" if synthesized["method_agreement"] else "low",
            "common_bias_types": list(common_types),
            "rule_only_types": list(unique_rule_types),
            "llm_only_types": list(unique_llm_types)
        }
        
        # Generate recommendation
        synthesized["recommendation"] = self._generate_recommendation(synthesized)
        
        return synthesized
    
    def _generate_synthesis_reasoning(self, rule_bias: bool, llm_bias: bool, 
                                    rule_conf: float, llm_conf: float,
                                    common_types: Set, rule_types: Set, llm_types: Set) -> str:
        """Generate detailed reasoning for synthesis"""
        reasoning_parts = []
        
        if rule_bias == llm_bias:
            if rule_bias:
                reasoning_parts.append("Both methods detected bias")
            else:
                reasoning_parts.append("Both methods found no significant bias")
        else:
            reasoning_parts.append("Methods disagree on bias presence")
        
        if common_types:
            reasoning_parts.append(f"Common bias types detected: {', '.join(common_types)}")
        
        if rule_types:
            reasoning_parts.append(f"Rule-based method found: {', '.join(rule_types)}")
        
        if llm_types:
            reasoning_parts.append(f"LLM analysis found: {', '.join(llm_types)}")
        
        confidence_desc = "high" if (rule_conf + llm_conf) / 2 > 0.7 else "moderate" if (rule_conf + llm_conf) / 2 > 0.4 else "low"
        reasoning_parts.append(f"Overall confidence: {confidence_desc}")
        
        return ". ".join(reasoning_parts)
    
    def _generate_recommendation(self, synthesized_results: Dict[str, Any]) -> str:
        """Generate actionable recommendation based on synthesis"""
        confidence = synthesized_results["confidence_score"]
        bias_detected = synthesized_results["final_bias_detected"]
        agreement = synthesized_results["method_agreement"]
        
        if bias_detected and confidence > 0.8 and agreement:
            return "High confidence bias detection - recommend content revision"
        elif bias_detected and confidence > 0.6:
            return "Moderate confidence bias detection - suggest review and potential revision"
        elif bias_detected and confidence > 0.4:
            return "Low confidence bias detection - consider human review"
        elif not agreement:
            return "Mixed results - recommend human expert review"
        else:
            return "No significant bias detected - content appears acceptable"