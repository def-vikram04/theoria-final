"""
Application configuration settings with comprehensive environment management
"""
import os
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseSettings, Field, validator
from functools import lru_cache
import logging

class DatabaseSettings(BaseSettings):
    """Database configuration settings"""
    url: Optional[str] = Field(None, env="DATABASE_URL")
    host: str = Field("localhost", env="DB_HOST")
    port: int = Field(5432, env="DB_PORT")
    name: str = Field("bias_detection", env="DB_NAME")
    user: str = Field("postgres", env="DB_USER")
    password: Optional[str] = Field(None, env="DB_PASSWORD")
    pool_size: int = Field(10, env="DB_POOL_SIZE")
    max_overflow: int = Field(20, env="DB_MAX_OVERFLOW")
    pool_timeout: int = Field(30, env="DB_POOL_TIMEOUT")
    
    class Config:
        env_prefix = "DB_"

class RedisSettings(BaseSettings):
    """Redis configuration for caching"""
    url: Optional[str] = Field(None, env="REDIS_URL")
    host: str = Field("localhost", env="REDIS_HOST")
    port: int = Field(6379, env="REDIS_PORT")
    db: int = Field(0, env="REDIS_DB")
    password: Optional[str] = Field(None, env="REDIS_PASSWORD")
    max_connections: int = Field(50, env="REDIS_MAX_CONNECTIONS")
    
    class Config:
        env_prefix = "REDIS_"

class LLMSettings(BaseSettings):
    """LLM provider configuration"""
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    default_provider: str = Field("openai", env="LLM_DEFAULT_PROVIDER")
    default_model: str = Field("gpt-3.5-turbo", env="LLM_DEFAULT_MODEL")
    timeout: int = Field(30, env="LLM_TIMEOUT")
    max_retries: int = Field(3, env="LLM_MAX_RETRIES")
    rate_limit_requests: int = Field(100, env="LLM_RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(3600, env="LLM_RATE_LIMIT_WINDOW")
    
    @validator('default_provider')
    def validate_provider(cls, v):
        allowed_providers = ['openai', 'anthropic', 'local']
        if v not in allowed_providers:
            raise ValueError(f'Provider must be one of {allowed_providers}')
        return v

class SecuritySettings(BaseSettings):
    """Security and authentication settings"""
    secret_key: str = Field(..., env="SECRET_KEY")
    algorithm: str = Field("HS256", env="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(7, env="REFRESH_TOKEN_EXPIRE_DAYS")
    password_min_length: int = Field(8, env="PASSWORD_MIN_LENGTH")
    max_login_attempts: int = Field(5, env="MAX_LOGIN_ATTEMPTS")
    lockout_duration_minutes: int = Field(15, env="LOCKOUT_DURATION_MINUTES")
    
    # API Key settings
    api_key_header: str = Field("X-API-Key", env="API_KEY_HEADER")
    require_api_key: bool = Field(False, env="REQUIRE_API_KEY")
    
    # CORS settings
    cors_origins: List[str] = Field(["*"], env="CORS_ORIGINS")
    cors_methods: List[str] = Field(["*"], env="CORS_METHODS")
    cors_headers: List[str] = Field(["*"], env="CORS_HEADERS")
    
    @validator('cors_origins', pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v

class MonitoringSettings(BaseSettings):
    """Monitoring and observability settings"""
    enable_metrics: bool = Field(True, env="ENABLE_METRICS")
    metrics_port: int = Field(9090, env="METRICS_PORT")
    enable_tracing: bool = Field(False, env="ENABLE_TRACING")
    jaeger_endpoint: Optional[str] = Field(None, env="JAEGER_ENDPOINT")
    
    # Health check settings
    health_check_interval: int = Field(30, env="HEALTH_CHECK_INTERVAL")
    health_check_timeout: int = Field(5, env="HEALTH_CHECK_TIMEOUT")
    
    # Performance monitoring
    slow_query_threshold: float = Field(1.0, env="SLOW_QUERY_THRESHOLD")
    enable_query_logging: bool = Field(False, env="ENABLE_QUERY_LOGGING")

class BiasDetectionSettings(BaseSettings):
    """Bias detection specific settings"""
    confidence_threshold: float = Field(0.5, env="BIAS_CONFIDENCE_THRESHOLD")
    max_text_length: int = Field(10000, env="MAX_TEXT_LENGTH")
    enable_llm_analysis: bool = Field(True, env="ENABLE_LLM_ANALYSIS")
    enable_rule_based_analysis: bool = Field(True, env="ENABLE_RULE_BASED_ANALYSIS")
    
    # Detection sensitivity levels
    sensitivity_levels: Dict[str, float] = Field(
        default={
            "low": 0.7,
            "medium": 0.5,
            "high": 0.3,
            "maximum": 0.1
        },
        env="SENSITIVITY_LEVELS"
    )
    
    # Bias type weights
    bias_type_weights: Dict[str, float] = Field(
        default={
            "gender": 1.0,
            "racial": 1.0,
            "age": 0.8,
            "religious": 0.9,
            "socioeconomic": 0.7,
            "disability": 0.9,
            "sexual_orientation": 0.9,
            "political": 0.6,
            "cultural": 0.7
        },
        env="BIAS_TYPE_WEIGHTS"
    )
    
    # Context multipliers
    context_multipliers: Dict[str, float] = Field(
        default={
            "professional": 1.3,
            "educational": 1.2,
            "healthcare": 1.4,
            "legal": 1.5,
            "social": 1.0,
            "entertainment": 0.8
        },
        env="CONTEXT_MULTIPLIERS"
    )

class CacheSettings(BaseSettings):
    """Caching configuration"""
    enable_caching: bool = Field(True, env="ENABLE_CACHING")
    cache_ttl: int = Field(3600, env="CACHE_TTL")  # 1 hour
    cache_max_size: int = Field(1000, env="CACHE_MAX_SIZE")
    
    # Cache keys TTL
    analysis_cache_ttl: int = Field(7200, env="ANALYSIS_CACHE_TTL")  # 2 hours
    llm_cache_ttl: int = Field(86400, env="LLM_CACHE_TTL")  # 24 hours
    user_cache_ttl: int = Field(1800, env="USER_CACHE_TTL")  # 30 minutes

class Settings(BaseSettings):
    """Main application settings"""
    
    # Basic app configuration
    app_name: str = Field("Advanced Bias Detection API", env="APP_NAME")
    app_version: str = Field("2.0.0", env="APP_VERSION")
    app_description: str = Field("Comprehensive bias detection and analysis system", env="APP_DESCRIPTION")
    
    # Server configuration
    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8000, env="PORT")
    debug: bool = Field(False, env="DEBUG")
    reload: bool = Field(False, env="RELOAD")
    workers: int = Field(1, env="WORKERS")
    
    # Environment
    environment: str = Field("development", env="ENVIRONMENT")
    
    # Logging configuration
    log_level: str = Field("INFO", env="LOG_LEVEL")
    log_format: str = Field(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        env="LOG_FORMAT"
    )
    log_file: Optional[str] = Field(None, env="LOG_FILE")
    log_rotation: str = Field("midnight", env="LOG_ROTATION")
    log_retention: int = Field(30, env="LOG_RETENTION")  # days
    
    # Rate limiting
    rate_limit_requests: int = Field(100, env="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(3600, env="RATE_LIMIT_WINDOW")  # 1 hour
    rate_limit_per_user: int = Field(1000, env="RATE_LIMIT_PER_USER")
    
    # File upload settings
    max_file_size: int = Field(10 * 1024 * 1024, env="MAX_FILE_SIZE")  # 10MB
    allowed_file_types: List[str] = Field(
        [".txt", ".pdf", ".docx", ".csv"],
        env="ALLOWED_FILE_TYPES"
    )
    upload_directory: str = Field("uploads", env="UPLOAD_DIRECTORY")
    
    # Email settings (for notifications)
    smtp_host: Optional[str] = Field(None, env="SMTP_HOST")
    smtp_port: int = Field(587, env="SMTP_PORT")
    smtp_username: Optional[str] = Field(None, env="SMTP_USERNAME")
    smtp_password: Optional[str] = Field(None, env="SMTP_PASSWORD")
    smtp_use_tls: bool = Field(True, env="SMTP_USE_TLS")
    
    # External service URLs
    webhook_url: Optional[str] = Field(None, env="WEBHOOK_URL")
    analytics_endpoint: Optional[str] = Field(None, env="ANALYTICS_ENDPOINT")
    
    # Feature flags
    enable_user_registration: bool = Field(True, env="ENABLE_USER_REGISTRATION")
    enable_batch_processing: bool = Field(True, env="ENABLE_BATCH_PROCESSING")
    enable_export_functionality: bool = Field(True, env="ENABLE_EXPORT_FUNCTIONALITY")
    enable_feedback_collection: bool = Field(True, env="ENABLE_FEEDBACK_COLLECTION")
    enable_analytics: bool = Field(True, env="ENABLE_ANALYTICS")
    
    # Nested settings
    database: DatabaseSettings = DatabaseSettings()
    redis: RedisSettings = RedisSettings()
    llm: LLMSettings = LLMSettings()
    security: SecuritySettings = SecuritySettings()
    monitoring: MonitoringSettings = MonitoringSettings()
    bias_detection: BiasDetectionSettings = BiasDetectionSettings()
    cache: CacheSettings = CacheSettings()
    
    # Computed properties
    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        return self.environment.lower() == "development"
    
    @property
    def is_testing(self) -> bool:
        return self.environment.lower() == "testing"
    
    # Validators
    @validator('log_level')
    def validate_log_level(cls, v):
        allowed_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in allowed_levels:
            raise ValueError(f'Log level must be one of {allowed_levels}')
        return v.upper()
    
    @validator('environment')
    def validate_environment(cls, v):
        allowed_envs = ['development', 'testing', 'staging', 'production']
        if v.lower() not in allowed_envs:
            raise ValueError(f'Environment must be one of {allowed_envs}')
        return v.lower()
    
    @validator('allowed_file_types', pre=True)
    def parse_file_types(cls, v):
        if isinstance(v, str):
            return [ext.strip() for ext in v.split(',')]
        return v
    
    # Configuration methods
    def get_database_url(self) -> str:
        """Get complete database URL"""
        if self.database.url:
            return self.database.url
        
        if self.database.password:
            return (f"postgresql://{self.database.user}:{self.database.password}"
                   f"@{self.database.host}:{self.database.port}/{self.database.name}")
        else:
            return (f"postgresql://{self.database.user}"
                   f"@{self.database.host}:{self.database.port}/{self.database.name}")
    
    def get_redis_url(self) -> str:
        """Get complete Redis URL"""
        if self.redis.url:
            return self.redis.url
        
        if self.redis.password:
            return f"redis://:{self.redis.password}@{self.redis.host}:{self.redis.port}/{self.redis.db}"
        else:
            return f"redis://{self.redis.host}:{self.redis.port}/{self.redis.db}"
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_config = {
            'version': 1,
            'disable_existing_loggers': False,
            'formatters': {
                'default': {
                    'format': self.log_format,
                },
                'detailed': {
                    'format': '%(asctime)s - %(name)s - %(levelname)s - %(module)s - %(funcName)s - %(message)s',
                },
            },
            'handlers': {
                'console': {
                    'class': 'logging.StreamHandler',
                    'level': self.log_level,
                    'formatter': 'default',
                },
            },
            'root': {
                'level': self.log_level,
                'handlers': ['console'],
            },
        }
        
        # Add file handler if log file is specified
        if self.log_file:
            log_config['handlers']['file'] = {
                'class': 'logging.handlers.TimedRotatingFileHandler',
                'filename': self.log_file,
                'when': self.log_rotation,
                'backupCount': self.log_retention,
                'level': self.log_level,
                'formatter': 'detailed',
            }
            log_config['root']['handlers'].append('file')
        
        logging.config.dictConfig(log_config)
    
    def get_cors_config(self) -> Dict[str, Any]:
        """Get CORS configuration"""
        return {
            "allow_origins": self.security.cors_origins,
            "allow_credentials": True,
            "allow_methods": self.security.cors_methods,
            "allow_headers": self.security.cors_headers,
        }
    
    def validate_configuration(self) -> List[str]:
        """Validate configuration and return list of issues"""
        issues = []
        
        # Check required settings for production
        if self.is_production:
            if not self.security.secret_key or self.security.secret_key == "your-secret-key":
                issues.append("SECRET_KEY must be set for production")
            
            if self.debug:
                issues.append("DEBUG should be False in production")
            
            if "*" in self.security.cors_origins:
                issues.append("CORS origins should be specific in production")
        
        # Check LLM configuration
        if self.bias_detection.enable_llm_analysis:
            if not self.llm.openai_api_key and not self.llm.anthropic_api_key:
                issues.append("At least one LLM API key must be configured")
        
        # Check database configuration
        if not self.database.url and not all([self.database.host, self.database.name]):
            issues.append("Database configuration is incomplete")
        
        return issues
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        
        # Allow extra fields for flexibility
        extra = "allow"

# Global settings instance with caching
@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

# Global settings instance
settings = get_settings()

# Environment-specific configurations
ENVIRONMENT_CONFIGS = {
    "development": {
        "debug": True,
        "log_level": "DEBUG",
        "reload": True,
    },
    "testing": {
        "debug": False,
        "log_level": "WARNING",
        "database": {"name": "bias_detection_test"},
    },
    "staging": {
        "debug": False,
        "log_level": "INFO",
        "monitoring": {"enable_metrics": True},
    },
    "production": {
        "debug": False,
        "log_level": "WARNING",
        "monitoring": {"enable_metrics": True, "enable_tracing": True},
        "security": {"require_api_key": True},
    }
}