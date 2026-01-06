"""
API endpoints for comprehensive bias analysis
This module provides REST API endpoints for analyzing text content for various types of bias,
including detailed explanations, confidence scoring, and improvement suggestions.
"""
import logging
import time
import asyncio
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Query, Path, Body
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field, validator
from starlette.status import HTTP_200_OK, HTTP_400_BAD_REQUEST, HTTP_422_UNPROCESSABLE_ENTITY

from app.core.bias_detector import BiasDetector
from app.core.reasoning_engine import ReasoningEngine
from app.services.llm_service import LLMService
from app.services.explanation_service import ExplanationService
from app.models.schemas import (
    BiasAnalysisRequest, BiasAnalysisResult, BiasPattern,
    AnalysisHistory, UserFeedback, SystemMetrics
)
from app.config.settings import settings
from app.utils.text_splitter import TextSplitter
from app.utils.normalizer import TextNormalizer

logger = logging.getLogger(__name__)
router = APIRouter()

# Enhanced request models
class DetailedAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=settings.max_text_length, description="Text to analyze for bias")
    analysis_type: str = Field(default="comprehensive", description="Type of analysis: basic, comprehensive, or detailed")
    include_suggestions: bool = Field(default=True, description="Include improvement suggestions")
    include_explanations: bool = Field(default=True, description="Include detailed explanations")
    include_confidence_breakdown: bool = Field(default=False, description="Include confidence score breakdown")
    target_bias_types: Optional[List[str]] = Field(default=None, description="Specific bias types to focus on")
    context_type: Optional[str] = Field(default=None, description="Context type: professional, academic, social, etc.")
    sensitivity_level: str = Field(default="medium", description="Sensitivity level: low, medium, high")
    
    @validator('analysis_type')
    def validate_analysis_type(cls, v):
        allowed_types = ['basic', 'comprehensive', 'detailed', 'quick']
        if v not in allowed_types:
            raise ValueError(f'analysis_type must be one of {allowed_types}')
        return v
    
    @validator('sensitivity_level')
    def validate_sensitivity_level(cls, v):
        allowed_levels = ['low', 'medium', 'high', 'maximum']
        if v not in allowed_levels:
            raise ValueError(f'sensitivity_level must be one of {allowed_levels}')
        return v

class BatchAnalysisRequest(BaseModel):
    texts: List[str] = Field(..., min_items=1, max_items=100, description="List of texts to analyze")
    analysis_type: str = Field(default="comprehensive", description="Type of analysis for all texts")
    include_summary: bool = Field(default=True, description="Include batch summary statistics")

class ComparisonRequest(BaseModel):
    original_text: str = Field(..., description="Original text")
    revised_text: str = Field(..., description="Revised text")
    comparison_type: str = Field(default="improvement", description="Type of comparison")

# Enhanced response models
class DetailedAnalysisResponse(BaseModel):
    analysis_id: str = Field(..., description="Unique analysis identifier")
    timestamp: datetime = Field(..., description="Analysis timestamp")
    bias_detected: bool = Field(..., description="Whether bias was detected")
    overall_confidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence score")
    severity_level: str = Field(..., description="Severity level of detected bias")
    
    # Detailed bias information
    bias_types: List[str] = Field(..., description="Types of bias detected")
    bias_patterns: List[BiasPattern] = Field(..., description="Specific patterns detected")
    confidence_breakdown: Dict[str, float] = Field(..., description="Confidence scores by bias type")
    
    # Analysis details
    text_statistics: Dict[str, Any] = Field(..., description="Text analysis statistics")
    processing_time: float = Field(..., description="Processing time in seconds")
    method_used: List[str] = Field(..., description="Detection methods used")
    
    # Explanations and suggestions
    explanation: str = Field(..., description="Detailed explanation of findings")
    suggestions: List[str] = Field(..., description="Improvement suggestions")
    alternative_phrasings: Optional[List[str]] = Field(None, description="Alternative phrasings")
    
    # Context analysis
    context_analysis: Optional[Dict[str, Any]] = Field(None, description="Contextual analysis results")
    sentiment_analysis: Optional[Dict[str, Any]] = Field(None, description="Sentiment analysis results")

class BatchAnalysisResponse(BaseModel):
    batch_id: str = Field(..., description="Batch analysis identifier")
    timestamp: datetime = Field(..., description="Batch analysis timestamp")
    total_texts: int = Field(..., description="Total number of texts analyzed")
    processing_time: float = Field(..., description="Total processing time")
    
    # Individual results
    results: List[DetailedAnalysisResponse] = Field(..., description="Individual analysis results")
    
    # Batch statistics
    summary_statistics: Dict[str, Any] = Field(..., description="Batch summary statistics")
    bias_distribution: Dict[str, int] = Field(..., description="Distribution of bias types")
    average_confidence: float = Field(..., description="Average confidence score")

# Utility functions
async def validate_text_input(text: str) -> str:
    """Validate and preprocess text input"""
    if not text or not text.strip():
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="Text input cannot be empty"
        )
    
    if len(text) > settings.max_text_length:
        raise HTTPException(
            status_code=HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Text length exceeds maximum limit of {settings.max_text_length} characters"
        )
    
    # Basic content validation
    if text.count('\n') > 1000:  # Prevent excessive line breaks
        raise HTTPException(
            status_code=HTTP_400_BAD_REQUEST,
            detail="Text contains too many line breaks"
        )
    
    return text.strip()

async def get_text_statistics(text: str) -> Dict[str, Any]:
    """Generate comprehensive text statistics"""
    splitter = TextSplitter()
    
    sentences = splitter.split_sentences(text)
    words = splitter.split_words(text)
    paragraphs = splitter.split_paragraphs(text)
    
    return {
        "character_count": len(text),
        "word_count": len(words),
        "sentence_count": len(sentences),
        "paragraph_count": len(paragraphs),
        "average_sentence_length": len(words) / len(sentences) if sentences else 0,
        "average_word_length": sum(len(word) for word in words) / len(words) if words else 0,
        "unique_words": len(set(words)),
        "lexical_diversity": len(set(words)) / len(words) if words else 0
    }

# Main analysis endpoints
@router.post("/analyze", response_model=DetailedAnalysisResponse, tags=["Analysis"])
async def analyze_text(
    request: DetailedAnalysisRequest,
    background_tasks: BackgroundTasks,
    detector: BiasDetector = Depends(),
    llm_service: LLMService = Depends(),
    explanation_service: ExplanationService = Depends()
):
    """
    Comprehensive bias analysis of text content
    
    This endpoint performs detailed bias analysis using multiple detection methods:
    - Rule-based pattern matching
    - Keyword analysis
    - AI-powered contextual analysis
    - Sentiment analysis
    - Reasoning engine synthesis
    
    Returns detailed results including confidence scores, explanations, and suggestions.
    """
    start_time = time.time()
    analysis_id = str(uuid4())
    
    try:
        # Validate input
        validated_text = await validate_text_input(request.text)
        
        # Get text statistics
        text_stats = await get_text_statistics(validated_text)
        
        # Initialize services
        reasoning_engine = ReasoningEngine()
        
        # Perform rule-based analysis
        logger.info(f"Starting rule-based analysis for {analysis_id}")
        rule_based_results = detector.detect_bias(
            validated_text,
            sensitivity_level=request.sensitivity_level,
            target_bias_types=request.target_bias_types
        )
        
        # Perform LLM analysis if enabled
        llm_results = {}
        if settings.enable_llm_analysis:
            logger.info(f"Starting LLM analysis for {analysis_id}")
            llm_results = await llm_service.analyze_bias(
                validated_text,
                analysis_type=request.analysis_type,
                context_type=request.context_type
            )
        
        # Synthesize results using reasoning engine
        logger.info(f"Synthesizing results for {analysis_id}")
        synthesized_results = reasoning_engine.synthesize_results(
            rule_based_results, llm_results
        )
        
        # Perform context analysis
        context_analysis = reasoning_engine.analyze_context(
            validated_text,
            rule_based_results.get("detected_patterns", [])
        )
        
        # Generate explanations
        explanation = ""
        if request.include_explanations:
            explanation = explanation_service.generate_explanation(
                validated_text, rule_based_results, llm_results
            )
        
        # Generate suggestions
        suggestions = []
        if request.include_suggestions:
            suggestions = await llm_service.generate_suggestions(
                validated_text,
                synthesized_results.get("bias_types", [])
            )
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Build response
        response = DetailedAnalysisResponse(
            analysis_id=analysis_id,
            timestamp=datetime.utcnow(),
            bias_detected=synthesized_results.get("final_bias_detected", False),
            overall_confidence=synthesized_results.get("confidence_score", 0.0),
            severity_level=_determine_severity_level(synthesized_results.get("confidence_score", 0.0)),
            bias_types=synthesized_results.get("bias_types", []),
            bias_patterns=[
                BiasPattern(
                    pattern=pattern,
                    bias_type="unknown",
                    confidence=0.5,
                    location=0
                ) for pattern in rule_based_results.get("detected_patterns", [])
            ],
            confidence_breakdown=_build_confidence_breakdown(rule_based_results, llm_results),
            text_statistics=text_stats,
            processing_time=processing_time,
            method_used=_get_methods_used(rule_based_results, llm_results),
            explanation=explanation,
            suggestions=suggestions,
            context_analysis=context_analysis if request.analysis_type == "detailed" else None,
            sentiment_analysis=await _perform_sentiment_analysis(validated_text) if request.analysis_type == "detailed" else None
        )
        
        # Log analysis for monitoring
        background_tasks.add_task(
            _log_analysis_result,
            analysis_id,
            request.dict(),
            response.dict()
        )
        
        logger.info(f"Analysis {analysis_id} completed in {processing_time:.3f}s")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Analysis {analysis_id} failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )

@router.post("/analyze/batch", response_model=BatchAnalysisResponse, tags=["Analysis"])
async def analyze_batch(
    request: BatchAnalysisRequest,
    background_tasks: BackgroundTasks
):
    """
    Batch analysis of multiple texts
    
    Analyzes multiple texts in a single request and provides both individual
    results and aggregate statistics.
    """
    start_time = time.time()
    batch_id = str(uuid4())
    
    try:
        logger.info(f"Starting batch analysis {batch_id} for {len(request.texts)} texts")
        
        # Process each text
        results = []
        for i, text in enumerate(request.texts):
            try:
                # Create individual request
                individual_request = DetailedAnalysisRequest(
                    text=text,
                    analysis_type=request.analysis_type
                )
                
                # Analyze individual text
                result = await analyze_text(individual_request, background_tasks)
                results.append(result)
                
            except Exception as e:
                logger.error(f"Failed to analyze text {i} in batch {batch_id}: {str(e)}")
                # Continue with other texts
                continue
        
        # Calculate batch statistics
        processing_time = time.time() - start_time
        summary_stats = _calculate_batch_statistics(results)
        bias_distribution = _calculate_bias_distribution(results)
        average_confidence = sum(r.overall_confidence for r in results) / len(results) if results else 0.0
        
        response = BatchAnalysisResponse(
            batch_id=batch_id,
            timestamp=datetime.utcnow(),
            total_texts=len(request.texts),
            processing_time=processing_time,
            results=results,
            summary_statistics=summary_stats,
            bias_distribution=bias_distribution,
            average_confidence=average_confidence
        )
        
        logger.info(f"Batch analysis {batch_id} completed in {processing_time:.3f}s")
        return response
        
    except Exception as e:
        logger.error(f"Batch analysis {batch_id} failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Batch analysis failed: {str(e)}"
        )

@router.post("/analyze/compare", tags=["Analysis"])
async def compare_texts(request: ComparisonRequest):
    """
    Compare two texts to show bias improvement
    
    Analyzes both original and revised texts and provides a comparison
    showing improvements or changes in bias detection.
    """
    try:
        # Analyze both texts
        original_request = DetailedAnalysisRequest(text=request.original_text)
        revised_request = DetailedAnalysisRequest(text=request.revised_text)
        
        original_result = await analyze_text(original_request, BackgroundTasks())
        revised_result = await analyze_text(revised_request, BackgroundTasks())
        
        # Calculate improvements
        comparison_result = {
            "comparison_id": str(uuid4()),
            "timestamp": datetime.utcnow(),
            "original_analysis": original_result,
            "revised_analysis": revised_result,
            "improvements": {
                "bias_reduction": original_result.overall_confidence - revised_result.overall_confidence,
                "bias_types_removed": list(set(original_result.bias_types) - set(revised_result.bias_types)),
                "bias_types_added": list(set(revised_result.bias_types) - set(original_result.bias_types)),
                "overall_improvement": original_result.overall_confidence > revised_result.overall_confidence
            },
            "recommendations": _generate_comparison_recommendations(original_result, revised_result)
        }
        
        return comparison_result
        
    except Exception as e:
        logger.error(f"Text comparison failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Comparison failed: {str(e)}"
        )

@router.get("/analyze/{analysis_id}", tags=["Analysis"])
async def get_analysis_result(analysis_id: str = Path(..., description="Analysis ID")):
    """
    Retrieve a previous analysis result by ID
    """
    # This would typically query a database
    # For now, return a placeholder response
    return {
        "analysis_id": analysis_id,
        "status": "This endpoint would retrieve stored analysis results",
        "note": "Implementation requires database integration"
    }

@router.post("/feedback", tags=["Feedback"])
async def submit_feedback(feedback: UserFeedback):
    """
    Submit feedback on analysis results
    
    Allows users to provide feedback on the accuracy of bias detection
    to improve the system over time.
    """
    try:
        # Process feedback (would typically store in database)
        feedback_id = str(uuid4())
        
        logger.info(f"Received feedback {feedback_id} for analysis {feedback.analysis_id}")
        
        return {
            "feedback_id": feedback_id,
            "status": "received",
            "message": "Thank you for your feedback. It will help improve our bias detection accuracy."
        }
        
    except Exception as e:
        logger.error(f"Feedback submission failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Failed to submit feedback"
        )

# Utility functions
def _determine_severity_level(confidence: float) -> str:
    """Determine severity level based on confidence score"""
    if confidence >= 0.8:
        return "high"
    elif confidence >= 0.5:
        return "medium"
    elif confidence >= 0.2:
        return "low"
    else:
        return "minimal"

def _build_confidence_breakdown(rule_results: Dict, llm_results: Dict) -> Dict[str, float]:
    """Build confidence breakdown by bias type"""
    breakdown = {}
    
    # Add rule-based confidences
    for bias_type in rule_results.get("bias_types", []):
        breakdown[f"{bias_type}_rule_based"] = rule_results.get("confidence_score", 0.0)
    
    # Add LLM confidences
    for bias_type in llm_results.get("bias_types", []):
        breakdown[f"{bias_type}_llm"] = llm_results.get("confidence_score", 0.0)
    
    return breakdown

def _get_methods_used(rule_results: Dict, llm_results: Dict) -> List[str]:
    """Get list of detection methods used"""
    methods = []
    
    if rule_results.get("bias_detected"):
        methods.extend(["rule_based", "pattern_matching", "keyword_analysis"])
    
    if llm_results.get("bias_detected"):
        methods.extend(["llm_analysis", "contextual_analysis"])
    
    return list(set(methods))

async def _perform_sentiment_analysis(text: str) -> Dict[str, Any]:
    """Perform sentiment analysis on text"""
    # Placeholder for sentiment analysis
    return {
        "sentiment": "neutral",
        "confidence": 0.5,
        "emotions": {
            "positive": 0.3,
            "negative": 0.2,
            "neutral": 0.5
        }
    }

def _calculate_batch_statistics(results: List[DetailedAnalysisResponse]) -> Dict[str, Any]:
    """Calculate statistics for batch analysis"""
    if not results:
        return {}
    
    bias_detected_count = sum(1 for r in results if r.bias_detected)
    
    return {
        "total_analyzed": len(results),
        "bias_detected_count": bias_detected_count,
        "bias_detection_rate": bias_detected_count / len(results),
        "average_confidence": sum(r.overall_confidence for r in results) / len(results),
        "average_processing_time": sum(r.processing_time for r in results) / len(results),
        "total_processing_time": sum(r.processing_time for r in results)
    }

def _calculate_bias_distribution(results: List[DetailedAnalysisResponse]) -> Dict[str, int]:
    """Calculate distribution of bias types"""
    distribution = {}
    
    for result in results:
        for bias_type in result.bias_types:
            distribution[bias_type] = distribution.get(bias_type, 0) + 1
    
    return distribution

def _generate_comparison_recommendations(original: DetailedAnalysisResponse, revised: DetailedAnalysisResponse) -> List[str]:
    """Generate recommendations based on text comparison"""
    recommendations = []
    
    if original.overall_confidence > revised.overall_confidence:
        recommendations.append("Good improvement! The revised text shows reduced bias indicators.")
    
    if len(original.bias_types) > len(revised.bias_types):
        recommendations.append("Successfully reduced the number of bias types detected.")
    
    if revised.overall_confidence > 0.5:
        recommendations.append("Consider further revisions to reduce remaining bias indicators.")
    
    return recommendations

async def _log_analysis_result(analysis_id: str, request_data: Dict, response_data: Dict):
    """Log analysis result for monitoring and improvement"""
    try:
        # This would typically log to a database or monitoring system
        logger.info(f"Analysis {analysis_id} logged successfully")
    except Exception as e:
        logger.error(f"Failed to log analysis {analysis_id}: {str(e)}")