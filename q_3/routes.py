from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from .database import get_db
from .models import Customer, Order, Restaurant
import aioredis

app = FastAPI()

REDIS_URL = "redis://localhost:6379"
CACHE_PREFIX = "zomato-cache"
DEFAULT_TTL = 300  # 5 minutes

@app.on_event("startup")
async def startup_event():
    redis = aioredis.from_url(REDIS_URL)
    FastAPICache.init(RedisBackend(redis), prefix=CACHE_PREFIX)

@app.on_event("shutdown")
async def shutdown_event():
    await FastAPICache.clear()

@cache(namespace="customers", expire=1800, key_builder=lambda *args, **kwargs: f"customer:{kwargs['customer_id']}")
async def get_customer_profile(customer_id: int, db: Session = Depends(get_db)):
    return db.query(Customer).filter(Customer.id == customer_id).first()

@cache(namespace="orders", expire=3600, condition=lambda order_status: order_status == "delivered")
async def get_order_details(order_id: int, db: Session = Depends(get_db)):
    return db.query(Order).filter(Order.id == order_id).first()

@cache(namespace="analytics:popular", expire=900)
async def get_popular_items(restaurant_id: int):
    cached = await FastAPICache.get(f"analytics:popular:{restaurant_id}")
    if cached:
        return cached
    popular_items = calculate_popular_items(restaurant_id)
    await FastAPICache.set(f"analytics:popular:{restaurant_id}", popular_items, expire=900)
    return popular_items

async def calculate_popular_items(restaurant_id: int):
    # Logic to calculate popular items
    return []

@app.on_event("startup")
async def warm_cache():
    # Pre-populate frequently accessed data
    await get_popular_items(1)  # Example restaurant ID

@app.task
async def refresh_analytics_cache():
    # Refresh high-priority caches before they expire
    await get_popular_items(1)  # Example restaurant ID

async def update_restaurant_rating(restaurant_id: int, new_rating: float):
    # Update database
    # Update cache immediately
    await FastAPICache.set(f"restaurants:rating:{restaurant_id}", new_rating, expire=1800)