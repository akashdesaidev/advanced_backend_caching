import pytest
from fastapi.testclient import TestClient
from main import app  # Assuming your FastAPI app is in main.py
from redis import Redis
import time

client = TestClient(app)

@pytest.fixture(scope="module")
def redis_client():
    redis = Redis(host='localhost', port=6379, db=0)
    yield redis
    redis.flushdb()  # Clear the database after tests

def test_cache_stats(redis_client):
    response = client.get("/cache/stats")
    assert response.status_code == 200
    assert "keys" in response.json()

def test_clear_cache(redis_client):
    response = client.delete("/cache/clear")
    assert response.status_code == 200
    assert response.json() == {"message": "Cache cleared"}

def test_clear_restaurant_cache(redis_client):
    response = client.delete("/cache/clear/restaurants")
    assert response.status_code == 200
    assert response.json() == {"message": "Restaurant cache cleared"}

def test_cache_performance(redis_client):
    restaurant_id = 1
    response = client.get(f"/demo/cache-test/{restaurant_id}")
    assert response.status_code == 200
    assert "CACHE MISS" in response.text

    # Measure response time for cache hit
    start_time = time.time()
    response = client.get(f"/demo/cache-test/{restaurant_id}")
    end_time = time.time()
    assert response.status_code == 200
    assert "CACHE HIT" in response.text
    assert (end_time - start_time) < 0.01  # Less than 10ms

def test_create_sample_data(redis_client):
    sample_data = {
        "name": "Test Restaurant",
        "cuisine": "Italian",
        "location": "Test Location"
    }
    response = client.post("/demo/sample-data", json=sample_data)
    assert response.status_code == 201
    assert response.json()["name"] == sample_data["name"]

def test_cache_invalidation_on_update(redis_client):
    restaurant_id = 1
    updated_data = {
        "name": "Updated Restaurant",
        "cuisine": "Italian",
        "location": "Updated Location"
    }
    response = client.put(f"/restaurants/{restaurant_id}", json=updated_data)
    assert response.status_code == 200

    # Check cache after update
    response = client.get(f"/demo/cache-test/{restaurant_id}")
    assert response.status_code == 200
    assert "CACHE MISS" in response.text

def test_cache_invalidation_on_delete(redis_client):
    restaurant_id = 1
    response = client.delete(f"/restaurants/{restaurant_id}")
    assert response.status_code == 204

    # Check cache after deletion
    response = client.get(f"/demo/cache-test/{restaurant_id}")
    assert response.status_code == 200
    assert "CACHE MISS" in response.text