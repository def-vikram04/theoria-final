"""
Service for generating comprehensive explanations of bias detection results
"""
from typing import Dict, Any, List, Optional, Tuple
import re
from collections import defaultdict

from app.core.prompt_templates import EXPLANATION_PROMPT
from app.core.bias_definitions import BIAS_CATEGORIES

class ExplanationService:
    def __init__(self):
        self.bias_categories = BIAS_CATEGORIES
        self.explanation_templates = self._load_explanation_templates()
        self.severity_descriptors = {
            "minimal": "very minor",
            "low": "mild",
            "medium": "moderate",
            "high": "significant",
            "very_high": "severe"
        }
        
    def generate_explanation(
        self, 
        text: str, 
        rule_results: Dict[str, Any], 
        llm_results: Dict[str, Any],
        context_type: Optional[str] = None
    ) -> str:
        """
        Generate a comprehensive explanation of bias detection results
        """
        bias_types = rule_results.get("bias_types", [])
        confidence_score = rule_results.get("confidence_score", 0.0)
        severity = rule_results.get("severity_level", "low")
        
        if not bias_types:
            return self._generate_no_bias_explanation(text, confidence_score)
        
        explanation_parts = []
        
        # Introduction based on confidence and severity
        intro = self._generate_introduction(confidence_score, severity, len(bias_types))
        explanation_parts.append(intro)
        
        # Detailed analysis for each bias type
        for bias_type in bias_types:
            type_explanation = self._explain_bias_type(bias_type, text, rule_results, llm_results)
            if type_explanation:
                explanation_parts.append(type_explanation)
        
        # Pattern analysis
        patterns = rule_results.get("detected_patterns", [])
        if patterns:
            pattern_explanation = self._explain_patterns(patterns, text)
            explanation_parts.append(pattern_explanation)
        
        # Contextual considerations
        if context_type:
            context_explanation = self._explain_context_impact(context_type, bias_types)
            explanation_parts.append(context_explanation)
        
        # LLM insights integration
        if llm_results.get("explanation"):
            llm_explanation = self._integrate_llm_insights(llm_results["explanation"])
            explanation_parts.append(llm_explanation)
        
        # Intersectional considerations
        intersectional = rule_results.get("intersectional_bias", [])
        if intersectional:
            intersectional_explanation = self._explain_intersectional_bias(intersectional)
            explanation_parts.append(intersectional_explanation)
        
        # Impact assessment
        impact_explanation = self._explain_potential_impact(bias_types, severity, context_type)
        explanation_parts.append(impact_explanation)
        
        # Recommendations and next steps
        recommendations = self._generate_recommendations(bias_types, severity, context_type)
        explanation_parts.append(recommendations)
        
        return " ".join(explanation_parts)
    
    def _generate_no_bias_explanation(self, text: str, confidence: float) -> str:
        """Generate explanation when no bias is detected"""
        if confidence < 0.2:
            return ("No significant bias indicators were detected in this text. "
                   "The language appears to be inclusive and respectful of different groups. "
                   "However, consider having others review the content to ensure it resonates "
                   "well with diverse audiences.")
        else:
            return ("While some potential bias indicators were identified, they fall below "
                   "the threshold for concern. The text generally uses inclusive language, "
                   "though minor improvements could enhance its accessibility to all readers.")
    
    def _generate_introduction(self, confidence: float, severity: str, bias_count: int) -> str:
        """Generate introduction based on analysis results"""
        confidence_desc = self._describe_confidence(confidence)
        severity_desc = self.severity_descriptors.get(severity, "moderate")
        
        if bias_count == 1:
            return (f"Our analysis detected {severity_desc} bias indicators with "
                   f"{confidence_desc} confidence. The text contains language that "
                   f"may unintentionally exclude or stereotype certain groups.")
        else:
            return (f"Our analysis identified {severity_desc} bias across {bias_count} "
                   f"different categories with {confidence_desc} confidence. "
                   f"Multiple forms of potentially problematic language were detected.")
    
    def _explain_bias_type(
        self, 
        bias_type: str, 
        text: str, 
        rule_results: Dict[str, Any], 
        llm_results: Dict[str, Any]
    ) -> str:
        """Explain a specific type of bias detected"""
        if bias_type not in self.bias_categories:
            return f"**{bias_type.title()} Bias**: Potential bias detected in this category."
        
        category_info = self.bias_categories[bias_type]
        description = category_info.get("description", "")
        
        explanation = f"**{bias_type.title()} Bias**: {description}"
        
        # Add specific examples if available
        examples = self._find_specific_examples(bias_type, text, rule_results)
        if examples:
            explanation += f" Specific concerns include: {', '.join(examples)}."
        
        # Add subcategory information if relevant
        subcategories = category_info.get("subcategories", [])
        if subcategories:
            relevant_subcategories = self._identify_relevant_subcategories(
                bias_type, text, subcategories
            )
            if relevant_subcategories:
                explanation += (f" This falls under {', '.join(relevant_subcategories)} "
                               f"within {bias_type} bias.")
        
        return explanation
    
    def _explain_patterns(self, patterns: List[str], text: str) -> str:
        """Explain detected patterns"""
        if len(patterns) == 1:
            return f"**Pattern Analysis**: The phrase '{patterns[0]}' was identified as potentially problematic."
        else:
            pattern_list = "', '".join(patterns[:3])  # Limit to first 3
            more_text = f" and {len(patterns) - 3} others" if len(patterns) > 3 else ""
            return (f"**Pattern Analysis**: Multiple concerning patterns were detected, "
                   f"including '{pattern_list}'{more_text}.")
    
    def _explain_context_impact(self, context_type: str, bias_types: List[str]) -> str:
        """Explain how context affects bias interpretation"""
        context_impacts = {
            "professional": "In professional settings, biased language can affect hiring, "
                          "promotion decisions, and workplace culture.",
            "educational": "In educational contexts, bias can impact student expectations "
                         "and academic opportunities.",
            "healthcare": "In healthcare settings, bias can affect quality of care and "
                        "patient outcomes.",
            "social": "In social contexts, biased language can harm relationships and "
                    "community cohesion."
        }
        
        base_impact = context_impacts.get(context_type, 
            "The context of this communication affects how bias is perceived and its potential impact.")
        
        return f"**Contextual Considerations**: {base_impact}"
    
    def _integrate_llm_insights(self, llm_explanation: str) -> str:
        """Integrate insights from LLM analysis"""
        # Clean and format LLM explanation
        cleaned = re.sub(r'\s+', ' ', llm_explanation.strip())
        if len(cleaned) > 200:
            cleaned = cleaned[:200] + "..."
        
        return f"**AI Analysis**: {cleaned}"
    
    def _explain_intersectional_bias(self, intersectional: List[Dict[str, Any]]) -> str:
        """Explain intersectional bias considerations"""
        if not intersectional:
            return ""
        
        if len(intersectional) == 1:
            item = intersectional[0]
            bias_types = item.get("bias_types", [])
            return (f"**Intersectional Impact**: This text may particularly affect individuals "
                   f"who experience both {' and '.join(bias_types)} bias simultaneously.")
        else:
            return (f"**Intersectional Impact**: Multiple intersectional bias patterns were "
                   f"detected, affecting individuals with overlapping marginalized identities.")
    
    def _explain_potential_impact(
        self, 
        bias_types: List[str], 
        severity: str, 
        context_type: Optional[str]
    ) -> str:
        """Explain potential impact of detected bias"""
        impact_levels = {
            "minimal": "minor discomfort or exclusion",
            "low": "mild alienation or misunderstanding",
            "medium": "significant exclusion or stereotype reinforcement",
            "high": "substantial harm to affected groups",
            "very_high": "severe discrimination or hostile environment"
        }
        
        impact_desc = impact_levels.get(severity, "negative effects")
        
        explanation = f"**Potential Impact**: This language may cause {impact_desc} for affected individuals."
        
        # Add specific group impacts
        affected_groups = self._identify_affected_groups(bias_types)
        if affected_groups:
            explanation += f" Groups that may be particularly affected include {', '.join(affected_groups)}."
        
        return explanation
    
    def _generate_recommendations(
        self, 
        bias_types: List[str], 
        severity: str, 
        context_type: Optional[str]
    ) -> str:
        """Generate specific recommendations for improvement"""
        recommendations = []
        
        # Type-specific recommendations
        type_recommendations = {
            "gender": "use gender-neutral language and avoid assumptions about gender roles",
            "racial": "focus on individual characteristics rather than racial generalizations",
            "age": "avoid age-related assumptions and focus on relevant qualifications",
            "religious": "respect religious diversity and avoid stereotypes about faith communities",
            "socioeconomic": "avoid assumptions about economic status and its relationship to character",
            "disability": "use person-first language and avoid outdated terminology",
            "sexual_orientation": "use inclusive language that doesn't assume heterosexuality",
            "political": "focus on specific policies rather than broad political characterizations",
            "cultural": "avoid cultural stereotypes and recognize diversity within cultures"
        }
        
        for bias_type in bias_types:
            if bias_type in type_recommendations:
                recommendations.append(type_recommendations[bias_type])
        
        # Severity-based recommendations
        if severity in ["high", "very_high"]:
            recommendations.append("consider significant revision of the problematic content")
        elif severity == "medium":
            recommendations.append("review and revise the identified problematic elements")
        else:
            recommendations.append("make minor adjustments to improve inclusivity")
        
        # Context-specific recommendations
        if context_type == "professional":
            recommendations.append("ensure compliance with workplace diversity and inclusion policies")
        elif context_type == "educational":
            recommendations.append("consider how this content affects all students' learning environment")
        
        if recommendations:
            rec_text = ", ".join(recommendations[:3])  # Limit to 3 recommendations
            return f"**Recommendations**: To improve inclusivity, {rec_text}."
        
        return "**Recommendations**: Consider revising the content to use more inclusive language."
    
    def _describe_confidence(self, confidence: float) -> str:
        """Convert confidence score to descriptive text"""
        if confidence >= 0.9:
            return "very high"
        elif confidence >= 0.7:
            return "high"
        elif confidence >= 0.5:
            return "moderate"
        elif confidence >= 0.3:
            return "low"
        else:
            return "very low"
    
    def _find_specific_examples(
        self, 
        bias_type: str, 
        text: str, 
        rule_results: Dict[str, Any]
    ) -> List[str]:
        """Find specific examples of bias in the text"""
        examples = []
        
        # Extract from bias matches if available
        bias_matches = rule_results.get("bias_matches", [])
        for match in bias_matches:
            if match.get("bias_type") == bias_type:
                matched_text = match.get("matched_text", "")
                if matched_text and len(matched_text) < 50:
                    examples.append(f"'{matched_text}'")
        
        return examples[:3]  # Limit to 3 examples
    
    def _identify_relevant_subcategories(
        self, 
        bias_type: str, 
        text: str, 
        subcategories: List[str]
    ) -> List[str]:
        """Identify which subcategories are relevant to the detected bias"""
        # Simple keyword matching for subcategories
        text_lower = text.lower()
        relevant = []
        
        subcategory_keywords = {
            "gender_stereotypes": ["naturally", "typical", "always", "never"],
            "microaggressions": ["articulate", "well-spoken", "surprising"],
            "professional_bias": ["leadership", "aggressive", "emotional"],
            "generational_stereotypes": ["millennial", "boomer", "generation"]
        }
        
        for subcategory in subcategories:
            keywords = subcategory_keywords.get(subcategory, [])
            if any(keyword in text_lower for keyword in keywords):
                relevant.append(subcategory.replace("_", " "))
        
        return relevant[:2]  # Limit to 2 subcategories
    
    def _identify_affected_groups(self, bias_types: List[str]) -> List[str]:
        """Identify groups that may be affected by the detected bias"""
        group_mapping = {
            "gender": ["women", "men", "non-binary individuals"],
            "racial": ["racial and ethnic minorities"],
            "age": ["older adults", "younger people"],
            "religious": ["religious communities"],
            "socioeconomic": ["people from different economic backgrounds"],
            "disability": ["people with disabilities"],
            "sexual_orientation": ["LGBTQ+ individuals"],
            "political": ["people with different political views"],
            "cultural": ["people from different cultural backgrounds"]
        }
        
        affected = []
        for bias_type in bias_types:
            if bias_type in group_mapping:
                affected.extend(group_mapping[bias_type])
        
        return list(set(affected))[:3]  # Remove duplicates and limit
    
    def _load_explanation_templates(self) -> Dict[str, str]:
        """Load explanation templates for different scenarios"""
        return {
            "high_confidence": "Strong indicators suggest this text contains bias that could significantly impact affected groups.",
            "low_confidence": "Some potential bias indicators were detected, though the evidence is not conclusive.",
            "multiple_types": "Multiple forms of bias were identified, creating compound effects on affected individuals.",
            "single_type": "A specific type of bias was detected that may affect certain groups.",
            "contextual": "The context of this communication amplifies the potential impact of the detected bias."
        }
    
    def explain_confidence_score(self, score: float) -> str:
        """Explain what the confidence score means"""
        if score >= 0.9:
            return "Very high confidence - multiple strong bias indicators detected with clear evidence"
        elif score >= 0.7:
            return "High confidence - clear bias patterns identified with supporting evidence"
        elif score >= 0.5:
            return "Moderate confidence - some bias indicators present with reasonable evidence"
        elif score >= 0.3:
            return "Low confidence - weak bias signals detected, may require human review"
        else:
            return "Very low confidence - minimal bias indicators, likely false positive"
    
    def generate_educational_content(self, bias_type: str) -> Dict[str, Any]:
        """Generate educational content about a specific bias type"""
        if bias_type not in self.bias_categories:
            return {"error": "Unknown bias type"}
        
        category_info = self.bias_categories[bias_type]
        
        return {
            "bias_type": bias_type,
            "definition": category_info.get("description", ""),
            "subcategories": category_info.get("subcategories", []),
            "common_examples": category_info.get("examples", [])[:5],
            "why_it_matters": f"Understanding {bias_type} bias helps create more inclusive communication",
            "how_to_avoid": f"Focus on individual characteristics rather than {bias_type}-based assumptions",
            "resources": [
                "Consider diverse perspectives when writing",
                "Review content with people from affected groups",
                "Use inclusive language guidelines"
            ]
        }