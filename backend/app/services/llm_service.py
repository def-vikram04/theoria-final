"""
LLM service for advanced bias analysis with multiple provider support
"""
import json
import asyncio
import aiohttp
import logging
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import time

from app.core.prompt_templates import (
    BIAS_ANALYSIS_PROMPT, SUGGESTION_PROMPT, EXPLANATION_PROMPT,
    COMPARISON_PROMPT, CONTEXTUAL_ANALYSIS_PROMPT
)
from app.config.settings import settings

logger = logging.getLogger(__name__)

class LLMProvider:
    """Base class for LLM providers"""
    def __init__(self, api_key: str, model_name: str):
        self.api_key = api_key
        self.model_name = model_name
        self.session = None
    
    async def initialize(self):
        """Initialize HTTP session"""
        self.session = aiohttp.ClientSession()
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()

class OpenAIProvider(LLMProvider):
    """OpenAI API provider"""
    def __init__(self, api_key: str, model_name: str = "gpt-3.5-turbo"):
        super().__init__(api_key, model_name)
        self.base_url = "https://api.openai.com/v1"
    
    async def generate_completion(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion using OpenAI API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.3
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    error_text = await response.text()
                    logger.error(f"OpenAI API error: {response.status} - {error_text}")
                    return ""
        except Exception as e:
            logger.error(f"OpenAI API request failed: {str(e)}")
            return ""

class AnthropicProvider(LLMProvider):
    """Anthropic Claude API provider"""
    def __init__(self, api_key: str, model_name: str = "claude-3-sonnet-20240229"):
        super().__init__(api_key, model_name)
        self.base_url = "https://api.anthropic.com/v1"
    
    async def generate_completion(self, prompt: str, max_tokens: int = 1000) -> str:
        """Generate completion using Anthropic API"""
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01"
        }
        
        payload = {
            "model": self.model_name,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}]
        }
        
        try:
            async with self.session.post(
                f"{self.base_url}/messages",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["content"][0]["text"]
                else:
                    error_text = await response.text()
                    logger.error(f"Anthropic API error: {response.status} - {error_text}")
                    return ""
        except Exception as e:
            logger.error(f"Anthropic API request failed: {str(e)}")
            return ""

class LLMService:
    def __init__(self, provider: str = "openai", model_name: str = None):
        self.provider_name = provider
        self.model_name = model_name or settings.default_llm_model
        self.provider = None
        self.fallback_responses = self._load_fallback_responses()
        self.request_cache = {}
        self.cache_ttl = 3600  # 1 hour
        
    async def initialize(self):
        """Initialize the LLM provider"""
        try:
            if self.provider_name == "openai" and settings.openai_api_key:
                self.provider = OpenAIProvider(settings.openai_api_key, self.model_name)
            elif self.provider_name == "anthropic" and settings.anthropic_api_key:
                self.provider = AnthropicProvider(settings.anthropic_api_key, self.model_name)
            else:
                logger.warning("No valid LLM provider configured, using fallback responses")
                return
            
            await self.provider.initialize()
            logger.info(f"LLM service initialized with {self.provider_name} provider")
            
        except Exception as e:
            logger.error(f"Failed to initialize LLM service: {str(e)}")
            self.provider = None
    
    async def cleanup(self):
        """Cleanup LLM service resources"""
        if self.provider:
            await self.provider.cleanup()
    
    async def analyze_bias(
        self, 
        text: str, 
        analysis_type: str = "comprehensive",
        context_type: Optional[str] = None,
        sensitivity_level: str = "medium"
    ) -> Dict[str, Any]:
        """
        Use LLM to analyze text for bias with comprehensive analysis
        """
        start_time = time.time()
        
        # Check cache first
        cache_key = f"analyze_{hash(text)}_{analysis_type}_{context_type}_{sensitivity_level}"
        cached_result = self._get_cached_result(cache_key)
        if cached_result:
            return cached_result
        
        # Format prompt with parameters
        prompt = BIAS_ANALYSIS_PROMPT.format(
            text=text,
            analysis_type=analysis_type,
            context_type=context_type or "general",
            sensitivity_level=sensitivity_level
        )
        
        try:
            if self.provider:
                response_text = await self.provider.generate_completion(prompt, max_tokens=1500)
                if response_text:
                    result = self._parse_llm_response(response_text)
                    result["processing_time"] = time.time() - start_time
                    result["provider_used"] = self.provider_name
                    
                    # Cache the result
                    self._cache_result(cache_key, result)
                    return result
            
            # Fallback to mock response
            logger.info("Using fallback response for bias analysis")
            return self._generate_fallback_analysis(text, analysis_type)
            
        except Exception as e:
            logger.error(f"LLM bias analysis failed: {str(e)}")
            return self._generate_fallback_analysis(text, analysis_type)
    
    async def generate_suggestions(
        self, 
        text: str, 
        bias_types: List[str],
        context_type: Optional[str] = None,
        severity: str = "medium"
    ) -> List[str]:
        """
        Generate alternative phrasings for biased text
        """
        if not bias_types:
            return []
        
        cache_key = f"suggestions_{hash(text)}_{hash(str(bias_types))}"
        cached_result = self._get_cached_result(cache_key)
        if cached_result:
            return cached_result
        
        suggestions = []
        
        for bias_type in bias_types[:3]:  # Limit to 3 types for performance
            prompt = SUGGESTION_PROMPT.format(
                text=text,
                bias_type=bias_type,
                context_type=context_type or "general",
                severity=severity
            )
            
            try:
                if self.provider:
                    response_text = await self.provider.generate_completion(prompt, max_tokens=800)
                    if response_text:
                        parsed_suggestions = self._parse_suggestions_response(response_text)
                        suggestions.extend(parsed_suggestions)
                
            except Exception as e:
                logger.error(f"Failed to generate suggestions for {bias_type}: {str(e)}")
        
        # Fallback suggestions if LLM fails
        if not suggestions:
            suggestions = self._generate_fallback_suggestions(bias_types)
        
        # Remove duplicates and limit results
        unique_suggestions = list(dict.fromkeys(suggestions))[:10]
        
        # Cache the result
        self._cache_result(cache_key, unique_suggestions)
        return unique_suggestions
    
    async def generate_explanation(
        self,
        text: str,
        bias_types: List[str],
        confidence_score: float,
        context_type: Optional[str] = None
    ) -> str:
        """
        Generate detailed explanation of bias detection results
        """
        cache_key = f"explanation_{hash(text)}_{hash(str(bias_types))}_{confidence_score}"
        cached_result = self._get_cached_result(cache_key)
        if cached_result:
            return cached_result
        
        prompt = EXPLANATION_PROMPT.format(
            text=text,
            bias_types=", ".join(bias_types),
            confidence_score=confidence_score,
            context_type=context_type or "general"
        )
        
        try:
            if self.provider:
                response_text = await self.provider.generate_completion(prompt, max_tokens=1000)
                if response_text:
                    # Cache and return
                    self._cache_result(cache_key, response_text)
                    return response_text
            
            # Fallback explanation
            return self._generate_fallback_explanation(bias_types, confidence_score)
            
        except Exception as e:
            logger.error(f"Failed to generate explanation: {str(e)}")
            return self._generate_fallback_explanation(bias_types, confidence_score)
    
    async def compare_texts(
        self,
        original_text: str,
        revised_text: str,
        context_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Compare original and revised texts for bias improvement
        """
        prompt = COMPARISON_PROMPT.format(
            original_text=original_text,
            revised_text=revised_text,
            context_type=context_type or "general"
        )
        
        try:
            if self.provider:
                response_text = await self.provider.generate_completion(prompt, max_tokens=1200)
                if response_text:
                    return self._parse_comparison_response(response_text)
            
            # Fallback comparison
            return self._generate_fallback_comparison()
            
        except Exception as e:
            logger.error(f"Failed to compare texts: {str(e)}")
            return self._generate_fallback_comparison()
    
    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """Parse and validate LLM response"""
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate required fields
                required_fields = ["bias_detected", "bias_types", "confidence_score"]
                if all(field in parsed for field in required_fields):
                    return parsed
            
            # If parsing fails, return structured fallback
            return {
                "bias_detected": False,
                "bias_types": [],
                "confidence_score": 0.0,
                "explanation": "Failed to parse LLM response",
                "error": "parsing_failed"
            }
            
        except json.JSONDecodeError:
            logger.error("Failed to parse LLM response as JSON")
            return {
                "bias_detected": False,
                "bias_types": [],
                "confidence_score": 0.0,
                "explanation": "Invalid JSON response from LLM",
                "error": "json_decode_error"
            }
    
    def _parse_suggestions_response(self, response: str) -> List[str]:
        """Parse suggestions from LLM response"""
        try:
            # Try to parse as JSON array
            json_start = response.find('[')
            json_end = response.rfind(']') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                parsed = json.loads(json_str)
                
                if isinstance(parsed, list):
                    suggestions = []
                    for item in parsed:
                        if isinstance(item, dict) and "alternative" in item:
                            suggestions.append(item["alternative"])
                        elif isinstance(item, str):
                            suggestions.append(item)
                    return suggestions
            
            # Fallback: extract lines that look like suggestions
            lines = response.split('\n')
            suggestions = []
            for line in lines:
                line = line.strip()
                if line and not line.startswith(('*', '-', '•')):
                    if len(line) > 10 and len(line) < 200:
                        suggestions.append(line)
            
            return suggestions[:5]  # Limit to 5 suggestions
            
        except Exception as e:
            logger.error(f"Failed to parse suggestions: {str(e)}")
            return []
    
    def _parse_comparison_response(self, response: str) -> Dict[str, Any]:
        """Parse comparison response from LLM"""
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                return json.loads(json_str)
            
            return self._generate_fallback_comparison()
            
        except Exception as e:
            logger.error(f"Failed to parse comparison response: {str(e)}")
            return self._generate_fallback_comparison()
    
    def _generate_fallback_analysis(self, text: str, analysis_type: str) -> Dict[str, Any]:
        """Generate fallback analysis when LLM is unavailable"""
        # Simple keyword-based fallback
        bias_indicators = {
            "gender": ["men", "women", "boys", "girls", "he", "she"],
            "racial": ["race", "ethnic", "black", "white", "asian"],
            "age": ["old", "young", "millennial", "boomer"],
            "religious": ["christian", "muslim", "jewish", "atheist"]
        }
        
        text_lower = text.lower()
        detected_types = []
        
        for bias_type, keywords in bias_indicators.items():
            if any(keyword in text_lower for keyword in keywords):
                detected_types.append(bias_type)
        
        return {
            "bias_detected": len(detected_types) > 0,
            "bias_types": detected_types,
            "confidence_score": 0.3 if detected_types else 0.0,
            "severity": "low" if detected_types else "minimal",
            "explanation": "Fallback analysis based on keyword detection",
            "provider_used": "fallback",
            "problematic_phrases": [],
            "suggestions": self._generate_fallback_suggestions(detected_types)
        }
    
    def _generate_fallback_suggestions(self, bias_types: List[str]) -> List[str]:
        """Generate fallback suggestions"""
        suggestions_map = {
            "gender": ["Use gender-neutral language", "Avoid gender stereotypes"],
            "racial": ["Focus on individual characteristics", "Avoid racial generalizations"],
            "age": ["Avoid age-based assumptions", "Focus on relevant qualifications"],
            "religious": ["Respect religious diversity", "Avoid religious stereotypes"]
        }
        
        suggestions = []
        for bias_type in bias_types:
            if bias_type in suggestions_map:
                suggestions.extend(suggestions_map[bias_type])
        
        return suggestions or ["Consider more inclusive language"]
    
    def _generate_fallback_explanation(self, bias_types: List[str], confidence: float) -> str:
        """Generate fallback explanation"""
        if not bias_types:
            return "No significant bias detected in the provided text."
        
        explanation = f"Potential {', '.join(bias_types)} bias detected with {confidence:.1%} confidence. "
        explanation += "Consider reviewing the language for more inclusive alternatives."
        
        return explanation
    
    def _generate_fallback_comparison(self) -> Dict[str, Any]:
        """Generate fallback comparison result"""
        return {
            "overall_improvement": "unknown",
            "bias_reduction_score": 0.5,
            "language_quality_score": 0.8,
            "inclusivity_score": 0.6,
            "improvements_made": ["Unable to analyze - LLM service unavailable"],
            "remaining_concerns": [],
            "additional_suggestions": ["Consider manual review"],
            "summary": "Comparison unavailable - using fallback response"
        }
    
    def _load_fallback_responses(self) -> Dict[str, Any]:
        """Load fallback responses for when LLM is unavailable"""
        return {
            "default_explanation": "Analysis completed using rule-based detection methods.",
            "default_suggestions": [
                "Use inclusive language that doesn't exclude any groups",
                "Focus on individual characteristics rather than group generalizations",
                "Consider the impact of your words on different audiences"
            ]
        }
    
    def _get_cached_result(self, cache_key: str) -> Optional[Any]:
        """Get result from cache if not expired"""
        if cache_key in self.request_cache:
            cached_item = self.request_cache[cache_key]
            if time.time() - cached_item["timestamp"] < self.cache_ttl:
                return cached_item["result"]
            else:
                # Remove expired item
                del self.request_cache[cache_key]
        return None
    
    def _cache_result(self, cache_key: str, result: Any):
        """Cache result with timestamp"""
        self.request_cache[cache_key] = {
            "result": result,
            "timestamp": time.time()
        }
        
        # Simple cache cleanup - remove oldest items if cache gets too large
        if len(self.request_cache) > 1000:
            oldest_key = min(self.request_cache.keys(), 
                           key=lambda k: self.request_cache[k]["timestamp"])
            del self.request_cache[oldest_key]