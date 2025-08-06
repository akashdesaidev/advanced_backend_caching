from fastapi import FastAPI, HTTPException, Depends
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from pydantic import BaseModel
from typing import List, Optional
import redis
import time

app = FastAPI()

# Redis configuration
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# Sample data storage
restaurants_db = {}

class Restaurant(BaseModel):
    id: int
    name: str
    cuisine: str
    active: bool

@app.on_event("startup")
async def startup():
    FastAPICache.init(RedisBackend(redis_client), prefix="fastapi-cache")

@app.post("/demo/sample-data", response_model=Restaurant)
async def create_sample_restaurant(restaurant: Restaurant):
    if restaurant.id in restaurants_db:
        raise HTTPException(status_code=400, detail="Restaurant already exists")
    restaurants_db[restaurant.id] = restaurant
    return restaurant

@app.get("/restaurants", response_model=List[Restaurant])
@cache(namespace="restaurants", expire=300)
async def get_restaurants():
    return list(restaurants_db.values())

@app.get("/restaurants/{restaurant_id}", response_model=Restaurant)
@cache(namespace="restaurants", expire=600)
async def get_restaurant(restaurant_id: int):
    restaurant = restaurants_db.get(restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

@app.delete("/restaurants/{restaurant_id}")
async def delete_restaurant(restaurant_id: int):
    if restaurant_id in restaurants_db:
        del restaurants_db[restaurant_id]
        await clear_restaurant_cache(restaurant_id)
        return {"detail": "Restaurant deleted"}
    raise HTTPException(status_code=404, detail="Restaurant not found")

@app.put("/restaurants/{restaurant_id}", response_model=Restaurant)
async def update_restaurant(restaurant_id: int, restaurant: Restaurant):
    if restaurant_id not in restaurants_db:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    restaurants_db[restaurant_id] = restaurant
    await clear_restaurant_cache(restaurant_id)
    return restaurant

async def clear_restaurant_cache(restaurant_id: int):
    await FastAPICache.clear(namespace="restaurants")
    await FastAPICache.clear(namespace=f"restaurants:{restaurant_id}")

@app.get("/cache/stats")
async def get_cache_stats():
    return {
        "cache_keys": redis_client.keys(),
        "cache_info": redis_client.info("memory")
    }

@app.delete("/cache/clear")
async def clear_cache():
    redis_client.flushdb()
    return {"detail": "Cache cleared"}

@app.delete("/cache/clear/restaurants")
async def clear_restaurant_cache():
    keys = redis_client.keys("fastapi-cache:restaurants*")
    for key in keys:
        redis_client.delete(key)
    return {"detail": "Restaurant cache cleared"}

@app.get("/demo/cache-test/{restaurant_id}")
async def cache_test(restaurant_id: int):
    start_time = time.time()
    restaurant = await get_restaurant(restaurant_id)
    elapsed_time = time.time() - start_time
    cache_status = "CACHE HIT" if elapsed_time < 0.01 else "CACHE MISS"
    return {
        "restaurant": restaurant,
        "cache_status": cache_status,
        "response_time": elapsed_time
    }