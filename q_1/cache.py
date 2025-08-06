from fastapi import FastAPI, HTTPException
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from pydantic import BaseModel
import redis
import time

app = FastAPI()

# Redis configuration
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# Initialize FastAPI Cache with Redis backend
@app.on_event("startup")
async def startup():
    FastAPICache.init(RedisBackend(redis_client), prefix="cache")

# Sample data model for restaurant
class Restaurant(BaseModel):
    id: int
    name: str
    cuisine: str
    active: bool

# In-memory storage for restaurants
restaurants_db = {}

# Cache management endpoints
@app.get("/cache/stats")
async def get_cache_stats():
    return {
        "cache_keys": redis_client.keys(),
        "cache_info": redis_client.info("keyspace")
    }

@app.delete("/cache/clear")
async def clear_cache():
    redis_client.flushdb()
    return {"message": "Cache cleared"}

@app.delete("/cache/clear/restaurants")
async def clear_restaurant_cache():
    for key in redis_client.keys("cache:restaurants:*"):
        redis_client.delete(key)
    return {"message": "Restaurant cache cleared"}

# Restaurant CRUD operations
@app.post("/restaurants/", response_model=Restaurant)
async def create_restaurant(restaurant: Restaurant):
    restaurants_db[restaurant.id] = restaurant
    # Invalidate cache on creation
    await clear_restaurant_cache()
    return restaurant

@app.get("/restaurants/{restaurant_id}", response_model=Restaurant)
@cache(namespace="restaurants", expire=600)
async def get_restaurant(restaurant_id: int):
    if restaurant_id not in restaurants_db:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurants_db[restaurant_id]

@app.get("/restaurants/", response_model=list[Restaurant])
@cache(namespace="restaurants", expire=300)
async def get_restaurants():
    return list(restaurants_db.values())

@app.put("/restaurants/{restaurant_id}", response_model=Restaurant)
async def update_restaurant(restaurant_id: int, restaurant: Restaurant):
    if restaurant_id not in restaurants_db:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    restaurants_db[restaurant_id] = restaurant
    # Invalidate cache on update
    await clear_restaurant_cache()
    return restaurant

@app.delete("/restaurants/{restaurant_id}")
async def delete_restaurant(restaurant_id: int):
    if restaurant_id not in restaurants_db:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    del restaurants_db[restaurant_id]
    # Invalidate cache on deletion
    await clear_restaurant_cache()
    return {"message": "Restaurant deleted"}

# Demo endpoints
@app.post("/demo/sample-data")
async def create_sample_data():
    sample_restaurants = [
        Restaurant(id=1, name="Pizza Place", cuisine="Italian", active=True),
        Restaurant(id=2, name="Sushi Spot", cuisine="Japanese", active=True),
        Restaurant(id=3, name="Burger Joint", cuisine="American", active=False),
    ]
    for restaurant in sample_restaurants:
        restaurants_db[restaurant.id] = restaurant
    return {"message": "Sample data created"}

@app.get("/demo/cache-test/{restaurant_id}")
@cache(namespace="restaurants", expire=300)
async def cache_test(restaurant_id: int):
    start_time = time.time()
    restaurant = await get_restaurant(restaurant_id)
    response_time = time.time() - start_time
    cache_status = "CACHE HIT" if redis_client.exists(f"cache:restaurants:{restaurant_id}") else "CACHE MISS"
    return {
        "restaurant": restaurant,
        "response_time": response_time,
        "cache_status": cache_status
    }