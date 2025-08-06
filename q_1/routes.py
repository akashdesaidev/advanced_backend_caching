from fastapi import FastAPI, HTTPException, Depends
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from pydantic import BaseModel
from typing import List, Optional
import redis

app = FastAPI()

# Redis configuration
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# Sample data structure for restaurant
class Restaurant(BaseModel):
    id: int
    name: str
    cuisine: str
    active: bool

# In-memory storage for restaurants
restaurants_db = []

# Cache management endpoints
@app.get("/cache/stats")
async def get_cache_stats():
    return {
        "cache_keys": redis_client.keys(),
        "cache_info": redis_client.info("memory")
    }

@app.delete("/cache/clear")
async def clear_cache():
    redis_client.flushall()
    return {"message": "Cache cleared"}

@app.delete("/cache/clear/restaurants")
async def clear_restaurant_cache():
    redis_client.delete("restaurants:*")
    return {"message": "Restaurant cache cleared"}

# Cache demonstration endpoint
@app.get("/demo/cache-test/{restaurant_id}")
@cache(namespace="restaurants", expire=600)
async def cache_test(restaurant_id: int):
    restaurant = next((r for r in restaurants_db if r.id == restaurant_id), None)
    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

# Sample data creation endpoint
@app.post("/demo/sample-data")
async def create_sample_data(restaurants: List[Restaurant]):
    for restaurant in restaurants:
        restaurants_db.append(restaurant)
    return {"message": "Sample restaurants created"}

# Restaurant listing endpoint with caching
@app.get("/restaurants", response_model=List[Restaurant])
@cache(namespace="restaurants", expire=300)
async def get_restaurants(active: Optional[bool] = None):
    if active is not None:
        return [r for r in restaurants_db if r.active == active]
    return restaurants_db

# Individual restaurant retrieval with caching
@app.get("/restaurants/{restaurant_id}", response_model=Restaurant)
@cache(namespace="restaurants", expire=600)
async def get_restaurant(restaurant_id: int):
    restaurant = next((r for r in restaurants_db if r.id == restaurant_id), None)
    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

# Restaurant update endpoint
@app.put("/restaurants/{restaurant_id}", response_model=Restaurant)
async def update_restaurant(restaurant_id: int, updated_restaurant: Restaurant):
    for index, restaurant in enumerate(restaurants_db):
        if restaurant.id == restaurant_id:
            restaurants_db[index] = updated_restaurant
            redis_client.delete(f"restaurants:{restaurant_id}")
            redis_client.delete("restaurants:*")
            return updated_restaurant
    raise HTTPException(status_code=404, detail="Restaurant not found")

# Restaurant deletion endpoint
@app.delete("/restaurants/{restaurant_id}")
async def delete_restaurant(restaurant_id: int):
    global restaurants_db
    restaurants_db = [r for r in restaurants_db if r.id != restaurant_id]
    redis_client.delete(f"restaurants:{restaurant_id}")
    redis_client.delete("restaurants:*")
    return {"message": "Restaurant deleted"}

# Initialize FastAPI cache with Redis
@app.on_event("startup")
async def startup():
    await FastAPICache.init(RedisBackend(redis_client), prefix="fastapi-cache")

@app.on_event("shutdown")
async def shutdown():
    await FastAPICache.clear()