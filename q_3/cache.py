import os
import aioredis
from fastapi import FastAPI, Depends
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisCache
from sqlalchemy.orm import Session
from .database import get_db

app = FastAPI()

# Redis configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
CACHE_PREFIX = "food_delivery_cache"
DEFAULT_TTL = 300  # 5 minutes

# Initialize Redis connection
async def init_redis():
    redis = await aioredis.from_url(REDIS_URL)
    return redis

@app.on_event("startup")
async def startup_event():
    redis = await init_redis()
    FastAPICache.init(RedisCache(redis), prefix=CACHE_PREFIX)

@app.on_event("shutdown")
async def shutdown_event():
    await FastAPICache.clear()

# Caching decorator for customer profiles
def cache(namespace: str, expire: int, key_builder=None):
    def decorator(func):
        async def wrapper(*args, **kwargs):
            key = key_builder(*args, **kwargs) if key_builder else f"{namespace}:{args}:{kwargs}"
            cached_value = await FastAPICache.get(key)
            if cached_value:
                return cached_value
            result = await func(*args, **kwargs)
            await FastAPICache.set(key, result, expire=expire)
            return result
        return wrapper
    return decorator

# Example of caching customer profile
@cache(namespace="customers", expire=1800, key_builder=lambda *args, **kwargs: f"customer:{kwargs['customer_id']}")
async def get_customer_profile(customer_id: int, db: Session = Depends(get_db)):
    # Fetch customer profile from database
    pass

# Example of caching order details with condition
@cache(namespace="orders", expire=3600, condition=lambda order_status: order_status == "delivered")
async def get_order_details(order_id: int, db: Session = Depends(get_db)):
    # Fetch order details from database
    pass

# Background cache warming
@app.on_event("startup")
async def warm_cache():
    # Pre-populate frequently accessed data
    pass

# Cache refresh strategy
@app.task
async def refresh_analytics_cache():
    # Refresh high-priority caches before they expire
    pass

# Write-through caching example
async def update_restaurant_rating(restaurant_id: int, new_rating: float):
    # Update database
    # Update cache immediately
    await FastAPICache.set(f"restaurants:rating:{restaurant_id}", new_rating, expire=1800)

# Cache-aside pattern example
async def get_popular_items(restaurant_id: int):
    # Try cache first
    cached = await FastAPICache.get(f"analytics:popular:{restaurant_id}")
    if cached:
        return cached

    # Calculate and cache
    popular_items = calculate_popular_items(restaurant_id)
    await FastAPICache.set(f"analytics:popular:{restaurant_id}", popular_items, expire=900)
    return popular_items

# Cache refresh strategy
@app.task
async def refresh_analytics_cache():
    # Refresh high-priority caches before they expire
    pass