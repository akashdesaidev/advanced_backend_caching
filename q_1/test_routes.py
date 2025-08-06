import pytest
from fastapi.testclient import TestClient
from main import app  # Assuming your FastAPI app is in main.py
from redis import Redis
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

# Initialize Redis for testing
redis_client = Redis(host='localhost', port=6379, db=0)
FastAPICache.init(RedisBackend(redis_client), prefix="fastapi-cache")

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_module():
    # Clear the cache before tests
    redis_client.flushdb()

def test_get_restaurant_list():
    response = client.get("/restaurants")
    assert response.status_code == 200
    assert "restaurants" in response.json()

def test_create_sample_data():
    sample_data = {
        "name": "Test Restaurant",
        "cuisine": "Italian",
        "location": "Test Location"
    }
    response = client.post("/demo/sample-data", json=sample_data)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Restaurant"

def test_get_restaurant_details():
    response = client.get("/restaurants/1")  # Assuming ID 1 exists
    assert response.status_code == 200
    assert response.json()["name"] == "Test Restaurant"

def test_cache_stats():
    response = client.get("/cache/stats")
    assert response.status_code == 200
    assert "keys" in response.json()

def test_clear_cache():
    response = client.delete("/cache/clear")
    assert response.status_code == 200
    assert response.json()["message"] == "Cache cleared"

def test_cache_clear_restaurants():
    response = client.delete("/cache/clear/restaurants")
    assert response.status_code == 200
    assert response.json()["message"] == "Restaurant cache cleared"

def test_cache_performance():
    response = client.get("/demo/cache-test/1")  # Assuming ID 1 exists
    assert response.status_code == 200
    assert "CACHE MISS" in response.text

    # Call again to check for cache hit
    response = client.get("/demo/cache-test/1")
    assert response.status_code == 200
    assert "CACHE HIT" in response.text

def test_search_by_cuisine():
    response = client.get("/restaurants/search?cuisine=Italian")
    assert response.status_code == 200
    assert len(response.json()) > 0

def test_active_restaurants():
    response = client.get("/restaurants/active")
    assert response.status_code == 200
    assert "active_restaurants" in response.json()