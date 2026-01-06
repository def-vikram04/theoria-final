"""
Pydantic schemas for API models with comprehensive data structures
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum

class SeverityLevel(str, Enum):
    MINIMAL = "minimal"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

class BiasType(str, Enum):
    GENDER = "gender"
    RACIAL = "racial"
    AGE = "age"
    RELIGIOUS = "religious"
    SOCIOECONOMIC = "socioeconomic"
    DISABILITY = "disability"
    SEXUAL_ORIENTATION = "sexual_orientation"
    POLITICAL = "political"
    CULTURAL = "cultural"

class AnalysisType(str, Enum):
    BASIC = "basic"
    COMPREHENSIVE = "comprehensive"
    DETAILED = "detailed"
    QUICK = "quick"

class BiasAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000, description="Text to analyze for bias")
    analysis_type: AnalysisType = Field(default=AnalysisType.COMPREHENSIVE, description="Type of analysis to perform")
    include_suggestions: bool = Field(default=True, description="Whether to include improvement suggestions")
    include_explanations: bool = Field(default=True, description="Whether to include detailed explanations")
    target_bias_types: Optional[List[BiasType]] = Field(default=None, description="Specific bias types to focus on")
    context_type: Optional[str] = Field(default=None, description="Context type: professional, academic, social, etc.")
    sensitivity_level: str = Field(default="medium", description="Detection sensitivity level")

    @validator('text')
    def validate_text_content(cls, v):
        if not v.strip():
            raise ValueError('Text cannot be empty or only whitespace')
        return v.strip()

class BiasPattern(BaseModel):
    pattern: str = Field(..., description="The detected pattern or phrase")
    bias_type: str = Field(..., description="Type of bias detected")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score for this pattern")
    location: int = Field(..., description="Character position in text")
    severity: SeverityLevel = Field(..., description="Severity level of this pattern")
    context: str = Field(..., description="Surrounding context")
    explanation: str = Field(..., description="Why this pattern indicates bias")

class ContextualFactor(BaseModel):
    factor_type: str = Field(..., description="Type of contextual factor")
    description: str = Field(..., description="Description of the factor")
    impact_score: float = Field(..., ge=0.0, le=1.0, description="Impact on bias interpretation")
    mitigation_factor: float = Field(..., ge=0.0, le=2.0, description="How much this mitigates or amplifies bias")

class StatisticalAnalysis(BaseModel):
    word_count: int = Field(..., description="Total word count")
    sentence_count: int = Field(..., description="Total sentence count")
    average_sentence_length: float = Field(..., description="Average words per sentence")
    lexical_diversity: float = Field(..., description="Ratio of unique words to total words")
    pronoun_distribution: Dict[str, int] = Field(..., description="Distribution of pronoun types")
    sentiment_indicators: Dict[str, Any] = Field(..., description="Sentiment analysis results")

class BiasAnalysisResult(BaseModel):
    analysis_id: str = Field(..., description="Unique analysis identifier")
    timestamp: datetime = Field(..., description="Analysis timestamp")
    bias_detected: bool = Field(..., description="Whether bias was detected")
    overall_confidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence score")
    severity_level: SeverityLevel = Field(..., description="Overall severity level")
    
    # Detailed bias information
    bias_types: List[str] = Field(..., description="Types of bias detected")
    bias_patterns: List[BiasPattern] = Field(..., description="Specific patterns detected")
    confidence_breakdown: Dict[str, float] = Field(..., description="Confidence scores by bias type")
    
    # Analysis metadata
    text_statistics: StatisticalAnalysis = Field(..., description="Statistical analysis of text")
    processing_time: float = Field(..., description="Processing time in seconds")
    methods_used: List[str] = Field(..., description="Detection methods employed")
    
    # Results and recommendations
    explanation: str = Field(..., description="Detailed explanation of findings")
    suggestions: List[str] = Field(..., description="Improvement suggestions")
    alternative_phrasings: Optional[List[str]] = Field(None, description="Alternative text suggestions")
    
    # Advanced analysis
    contextual_factors: List[ContextualFactor] = Field(..., description="Contextual analysis results")
    intersectional_bias: List[Dict[str, Any]] = Field(..., description="Intersectional bias analysis")

class BatchAnalysisRequest(BaseModel):
    texts: List[str] = Field(..., min_items=1, max_items=100, description="List of texts to analyze")
    analysis_type: AnalysisType = Field(default=AnalysisType.COMPREHENSIVE, description="Analysis type for all texts")
    include_summary: bool = Field(default=True, description="Include batch summary statistics")
    parallel_processing: bool = Field(default=True, description="Process texts in parallel")

class BatchAnalysisResponse(BaseModel):
    batch_id: str = Field(..., description="Batch analysis identifier")
    timestamp: datetime = Field(..., description="Batch processing timestamp")
    total_texts: int = Field(..., description="Total number of texts processed")
    successful_analyses: int = Field(..., description="Number of successful analyses")
    failed_analyses: int = Field(..., description="Number of failed analyses")
    processing_time: float = Field(..., description="Total processing time")
    
    # Individual results
    results: List[BiasAnalysisResult] = Field(..., description="Individual analysis results")
    
    # Batch statistics
    summary_statistics: Dict[str, Any] = Field(..., description="Aggregate statistics")
    bias_distribution: Dict[str, int] = Field(..., description="Distribution of bias types across batch")
    average_confidence: float = Field(..., description="Average confidence score")
    severity_distribution: Dict[str, int] = Field(..., description="Distribution of severity levels")

class ComparisonRequest(BaseModel):
    original_text: str = Field(..., description="Original text")
    revised_text: str = Field(..., description="Revised text")
    comparison_type: str = Field(default="improvement", description="Type of comparison to perform")
    focus_areas: Optional[List[str]] = Field(None, description="Specific areas to focus comparison on")

class ComparisonResult(BaseModel):
    comparison_id: str = Field(..., description="Unique comparison identifier")
    timestamp: datetime = Field(..., description="Comparison timestamp")
    
    original_analysis: BiasAnalysisResult = Field(..., description="Analysis of original text")
    revised_analysis: BiasAnalysisResult = Field(..., description="Analysis of revised text")
    
    improvement_metrics: Dict[str, float] = Field(..., description="Quantified improvements")
    bias_reduction_score: float = Field(..., ge=0.0, le=1.0, description="Overall bias reduction score")
    
    improvements_made: List[str] = Field(..., description="Specific improvements identified")
    remaining_issues: List[str] = Field(..., description="Issues that still need attention")
    recommendations: List[str] = Field(..., description="Further improvement suggestions")

class AnalysisHistory(BaseModel):
    id: str = Field(..., description="History record identifier")
    user_id: Optional[str] = Field(None, description="User identifier if available")
    text_hash: str = Field(..., description="Hash of analyzed text for privacy")
    analysis_type: AnalysisType = Field(..., description="Type of analysis performed")
    result_summary: Dict[str, Any] = Field(..., description="Summary of analysis results")
    timestamp: datetime = Field(..., description="Analysis timestamp")
    processing_time: float = Field(..., description="Time taken for analysis")

class UserFeedback(BaseModel):
    analysis_id: str = Field(..., description="ID of the analysis being reviewed")
    feedback_type: str = Field(..., description="Type of feedback: correct, incorrect, partially_correct")
    accuracy_rating: Optional[int] = Field(None, ge=1, le=5, description="Accuracy rating 1-5")
    comments: Optional[str] = Field(None, max_length=1000, description="Additional feedback comments")
    suggested_bias_types: Optional[List[str]] = Field(None, description="User's suggested bias types")
    suggested_severity: Optional[SeverityLevel] = Field(None, description="User's suggested severity")
    helpful_rating: Optional[int] = Field(None, ge=1, le=5, description="How helpful was the analysis")

class SystemMetrics(BaseModel):
    timestamp: datetime = Field(..., description="Metrics collection timestamp")
    total_analyses: int = Field(..., description="Total number of analyses performed")
    analyses_last_24h: int = Field(..., description="Analyses in last 24 hours")
    bias_detection_rate: float = Field(..., description="Percentage of texts with bias detected")
    average_confidence: float = Field(..., description="Average confidence score")
    average_processing_time: float = Field(..., description="Average processing time in seconds")
    
    most_common_bias_types: List[Dict[str, Union[str, int]]] = Field(..., description="Most frequently detected bias types")
    severity_distribution: Dict[str, int] = Field(..., description="Distribution of severity levels")
    context_type_distribution: Dict[str, int] = Field(..., description="Distribution of context types")
    
    accuracy_metrics: Dict[str, float] = Field(..., description="Accuracy metrics from user feedback")
    user_satisfaction: Dict[str, float] = Field(..., description="User satisfaction metrics")

class ErrorResponse(BaseModel):
    error_code: str = Field(..., description="Error code identifier")
    error_message: str = Field(..., description="Human-readable error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(..., description="Error timestamp")
    request_id: Optional[str] = Field(None, description="Request identifier for tracking")

class HealthCheckResponse(BaseModel):
    status: str = Field(..., description="Overall system status")
    timestamp: datetime = Field(..., description="Health check timestamp")
    version: str = Field(..., description="API version")
    uptime: float = Field(..., description="System uptime in seconds")
    
    services: Dict[str, str] = Field(..., description="Status of individual services")
    performance_metrics: Dict[str, float] = Field(..., description="Performance indicators")
    resource_usage: Dict[str, Any] = Field(..., description="System resource usage")

class ConfigurationUpdate(BaseModel):
    setting_name: str = Field(..., description="Name of setting to update")
    setting_value: Any = Field(..., description="New value for the setting")
    update_reason: Optional[str] = Field(None, description="Reason for the update")
    effective_immediately: bool = Field(default=True, description="Whether change takes effect immediately")

class ExportRequest(BaseModel):
    start_date: Optional[datetime] = Field(None, description="Start date for data export")
    end_date: Optional[datetime] = Field(None, description="End date for data export")
    include_text: bool = Field(default=False, description="Whether to include original text")
    format: str = Field(default="json", description="Export format: json, csv, xlsx")
    filters: Optional[Dict[str, Any]] = Field(None, description="Additional filters for export")

class TrainingDataPoint(BaseModel):
    text: str = Field(..., description="Training text sample")
    expected_bias_types: List[str] = Field(..., description="Expected bias types")
    expected_severity: SeverityLevel = Field(..., description="Expected severity level")
    context_type: str = Field(..., description="Context type for this sample")
    explanation: str = Field(..., description="Explanation of why this is biased")
    created_by: Optional[str] = Field(None, description="Creator of this training sample")
    validated: bool = Field(default=False, description="Whether this sample has been validated")