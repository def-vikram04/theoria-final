"""
Main FastAPI application entry point for Advanced Bias Detection System
This module initializes the FastAPI application with comprehensive middleware,
routing, error handling, logging, and monitoring capabilities.
"""
import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional
import asyncio
from datetime import datetime

from fastapi import FastAPI, Request, Response, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import RedirectResponse

from app.api.analyze import router as analyze_router
from app.config.settings import settings
from app.core.bias_detector import BiasDetector
from app.services.llm_service import LLMService
from app.utils.normalizer import TextNormalizer

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format=settings.log_format,
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log") if settings.debug else logging.NullHandler()
    ]
)
logger = logging.getLogger(__name__)

# Global instances for dependency injection
bias_detector_instance = None
llm_service_instance = None
text_normalizer_instance = None

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Custom middleware for request logging and monitoring"""
    
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        start_time = time.time()
        
        # Log incoming request
        logger.info(f"Request {request_id}: {request.method} {request.url}")
        
        # Add request ID to headers
        request.state.request_id = request_id
        
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            
            # Log response
            logger.info(
                f"Request {request_id} completed: "
                f"status={response.status_code} "
                f"time={process_time:.3f}s"
            )
            
            # Add custom headers
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(process_time)
            
            return response
            
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(
                f"Request {request_id} failed: "
                f"error={str(e)} "
                f"time={process_time:.3f}s"
            )
            raise

class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple rate limiting middleware"""
    
    def __init__(self, app, calls: int = 100, period: int = 3600):
        super().__init__(app)
        self.calls = calls
        self.period = period
        self.clients = {}
    
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        current_time = time.time()
        
        # Clean old entries
        self.clients = {
            ip: timestamps for ip, timestamps in self.clients.items()
            if any(t > current_time - self.period for t in timestamps)
        }
        
        # Check rate limit
        if client_ip in self.clients:
            self.clients[client_ip] = [
                t for t in self.clients[client_ip] 
                if t > current_time - self.period
            ]
            
            if len(self.clients[client_ip]) >= self.calls:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded"}
                )
        else:
            self.clients[client_ip] = []
        
        self.clients[client_ip].append(current_time)
        return await call_next(request)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events"""
    # Startup
    logger.info("Starting Bias Detection API...")
    
    global bias_detector_instance, llm_service_instance, text_normalizer_instance
    
    try:
        # Initialize core services
        bias_detector_instance = BiasDetector()
        llm_service_instance = LLMService()
        text_normalizer_instance = TextNormalizer()
        
        # Warm up services
        await warmup_services()
        
        logger.info("All services initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Bias Detection API...")
    await cleanup_services()
    logger.info("Shutdown complete")

async def warmup_services():
    """Warm up services with test data"""
    try:
        # Test bias detector
        test_text = "This is a test sentence for warmup."
        bias_detector_instance.detect_bias(test_text)
        
        # Test text normalizer
        text_normalizer_instance.normalize(test_text)
        
        logger.info("Service warmup completed")
        
    except Exception as e:
        logger.warning(f"Service warmup failed: {e}")

async def cleanup_services():
    """Cleanup services and resources"""
    try:
        # Close any open connections, cleanup resources
        if llm_service_instance:
            await llm_service_instance.cleanup()
        
        logger.info("Service cleanup completed")
        
    except Exception as e:
        logger.warning(f"Service cleanup failed: {e}")

# Create FastAPI application with enhanced configuration
app = FastAPI(
    title="Advanced Bias Detection API",
    version="2.0.0",
    description="""
    A comprehensive API for detecting and analyzing bias in text content.
    
    Features:
    - Multi-layered bias detection using rule-based and AI methods
    - Support for multiple bias types (gender, racial, age, religious, etc.)
    - Detailed explanations and suggestions for improvement
    - Real-time analysis with confidence scoring
    - Comprehensive logging and monitoring
    
    This API helps organizations and individuals identify potential bias
    in their written content and provides actionable suggestions for
    creating more inclusive language.
    """,
    contact={
        "name": "Bias Detection Team",
        "email": "support@biasdetection.com",
        "url": "https://biasdetection.com"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    },
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url="/openapi.json" if settings.debug else None,
    lifespan=lifespan
)

# Security
security = HTTPBearer(auto_error=False)

# Add comprehensive middleware stack
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=settings.cors_methods,
    allow_headers=settings.cors_headers,
    expose_headers=["X-Request-ID", "X-Process-Time"]
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"] if settings.debug else ["biasdetection.com", "*.biasdetection.com"]
)

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(RequestLoggingMiddleware)

if not settings.debug:
    app.add_middleware(
        RateLimitMiddleware,
        calls=settings.rate_limit_requests,
        period=settings.rate_limit_window
    )

# Dependency injection functions
async def get_bias_detector() -> BiasDetector:
    """Get bias detector instance"""
    if bias_detector_instance is None:
        raise HTTPException(
            status_code=503,
            detail="Bias detector service not available"
        )
    return bias_detector_instance

async def get_llm_service() -> LLMService:
    """Get LLM service instance"""
    if llm_service_instance is None:
        raise HTTPException(
            status_code=503,
            detail="LLM service not available"
        )
    return llm_service_instance

async def get_text_normalizer() -> TextNormalizer:
    """Get text normalizer instance"""
    if text_normalizer_instance is None:
        raise HTTPException(
            status_code=503,
            detail="Text normalizer service not available"
        )
    return text_normalizer_instance

# Custom exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom HTTP exception handler"""
    request_id = getattr(request.state, 'request_id', 'unknown')
    
    logger.error(f"HTTP Exception in request {request_id}: {exc.detail}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "request_id": request_id,
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url)
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """General exception handler"""
    request_id = getattr(request.state, 'request_id', 'unknown')
    
    logger.error(f"Unhandled exception in request {request_id}: {str(exc)}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "request_id": request_id,
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url)
        }
    )

# Include API routers
app.include_router(
    analyze_router, 
    prefix="/api/v1", 
    tags=["Bias Analysis"],
    dependencies=[Depends(security)] if not settings.debug else []
)

# Root endpoints
@app.get("/", tags=["System"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Advanced Bias Detection API",
        "version": "2.0.0",
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat(),
        "features": [
            "Multi-layered bias detection",
            "AI-powered analysis",
            "Real-time processing",
            "Comprehensive reporting",
            "Multiple bias categories"
        ],
        "endpoints": {
            "analysis": "/api/v1/analyze",
            "health": "/health",
            "metrics": "/metrics",
            "docs": "/docs" if settings.debug else "disabled"
        }
    }

@app.get("/health", tags=["System"])
async def health_check():
    """Comprehensive health check endpoint"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "2.0.0",
        "services": {}
    }
    
    # Check bias detector
    try:
        if bias_detector_instance:
            test_result = bias_detector_instance.detect_bias("test")
            health_status["services"]["bias_detector"] = "healthy"
        else:
            health_status["services"]["bias_detector"] = "unavailable"
            health_status["status"] = "degraded"
    except Exception as e:
        health_status["services"]["bias_detector"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check LLM service
    try:
        if llm_service_instance:
            health_status["services"]["llm_service"] = "healthy"
        else:
            health_status["services"]["llm_service"] = "unavailable"
    except Exception as e:
        health_status["services"]["llm_service"] = f"error: {str(e)}"
    
    # Check text normalizer
    try:
        if text_normalizer_instance:
            normalized = text_normalizer_instance.normalize("test")
            health_status["services"]["text_normalizer"] = "healthy"
        else:
            health_status["services"]["text_normalizer"] = "unavailable"
    except Exception as e:
        health_status["services"]["text_normalizer"] = f"error: {str(e)}"
    
    return health_status

@app.get("/metrics", tags=["System"])
async def get_metrics():
    """System metrics endpoint"""
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": "calculated_uptime_here",
        "requests_processed": "counter_here",
        "average_response_time": "avg_time_here",
        "error_rate": "error_percentage_here",
        "active_connections": "connection_count_here",
        "memory_usage": "memory_stats_here",
        "bias_detection_stats": {
            "total_analyses": "count_here",
            "bias_detected_percentage": "percentage_here",
            "most_common_bias_types": ["gender", "age", "racial"]
        }
    }

@app.get("/info", tags=["System"])
async def get_info():
    """Detailed API information"""
    return {
        "api_name": "Advanced Bias Detection API",
        "version": "2.0.0",
        "description": "Comprehensive bias detection and analysis system",
        "supported_bias_types": [
            "gender", "racial", "age", "religious", "socioeconomic",
            "disability", "sexual_orientation", "political", "cultural"
        ],
        "detection_methods": [
            "rule_based_patterns",
            "keyword_matching",
            "ai_powered_analysis",
            "contextual_reasoning",
            "sentiment_analysis"
        ],
        "features": {
            "real_time_analysis": True,
            "batch_processing": True,
            "confidence_scoring": True,
            "detailed_explanations": True,
            "improvement_suggestions": True,
            "multi_language_support": False,
            "api_rate_limiting": True,
            "request_logging": True
        },
        "limits": {
            "max_text_length": settings.max_text_length,
            "rate_limit_requests": settings.rate_limit_requests,
            "rate_limit_window": settings.rate_limit_window
        }
    }

# Custom OpenAPI schema
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="Advanced Bias Detection API",
        version="2.0.0",
        description="Comprehensive API for detecting and analyzing bias in text content",
        routes=app.routes,
    )
    
    # Add custom schema extensions
    openapi_schema["info"]["x-logo"] = {
        "url": "https://biasdetection.com/logo.png"
    }
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi