import os

# Redis configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
CACHE_PREFIX = os.getenv("CACHE_PREFIX", "zomato-cache")
DEFAULT_TTL = int(os.getenv("DEFAULT_TTL", 300))  # 5 minutes

# Environment-specific cache settings
DEVELOPMENT_TTL = int(os.getenv("DEVELOPMENT_TTL", 60))    # Short for testing
PRODUCTION_TTL = int(os.getenv("PRODUCTION_TTL", 1800))    # Longer for production

# Caching settings for different data types
STATIC_DATA_TTL = int(os.getenv("STATIC_DATA_TTL", 1800))  # 30 minutes
DYNAMIC_DATA_TTL = int(os.getenv("DYNAMIC_DATA_TTL", 300))  # 5 minutes
REAL_TIME_DATA_TTL = int(os.getenv("REAL_TIME_DATA_TTL", 30))  # 30 seconds
ANALYTICS_DATA_TTL = int(os.getenv("ANALYTICS_DATA_TTL", 900))  # 15 minutes

# Cache namespaces
CACHE_NAMESPACES = {
    "customers": "customers",
    "orders": "orders",
    "restaurants": "restaurants",
    "analytics": "analytics",
}

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./test.db")  # Default to SQLite for testing

# Application settings
APP_NAME = os.getenv("APP_NAME", "Food Delivery System")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")