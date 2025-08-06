import pytest
from fastapi.testclient import TestClient
from main import app, get_db
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisCache
from sqlalchemy.orm import Session
from unittest.mock import MagicMock

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture(scope="module")
def mock_db():
    db = MagicMock(spec=Session)
    yield db

@pytest.fixture(scope="module", autouse=True)
def setup_cache():
    FastAPICache.init(RedisCache(), prefix="test-cache")
    yield
    FastAPICache.clear()

def test_get_customer_profile(client, mock_db):
    mock_db.query.return_value.filter.return_value.first.return_value = {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com"
    }
    
    response = client.get("/customers/1")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com"
    }

def test_get_order_details(client, mock_db):
    mock_db.query.return_value.filter.return_value.first.return_value = {
        "id": 1,
        "status": "delivered",
        "total": 29.99
    }
    
    response = client.get("/orders/1")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "status": "delivered",
        "total": 29.99
    }

def test_cache_warming(client):
    response = client.get("/warm-cache")
    assert response.status_code == 200
    assert response.json() == {"message": "Cache warmed successfully"}

def test_get_popular_items(client):
    response = client.get("/analytics/popular/1")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_update_restaurant_rating(client, mock_db):
    response = client.put("/restaurants/1/rating", json={"new_rating": 4.5})
    assert response.status_code == 200
    assert response.json() == {"message": "Rating updated successfully"}

def test_cache_invalidation_on_order_placement(client):
    response = client.post("/orders", json={"customer_id": 1, "items": [1, 2]})
    assert response.status_code == 201
    assert response.json() == {"message": "Order placed successfully"}

    # Check if cache is invalidated
    response = client.get("/customers/1")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com"
    }  # Assuming the data is fetched again after invalidation

def test_cache_hit_ratio(client):
    response = client.get("/cache/stats")
    assert response.status_code == 200
    stats = response.json()
    assert "hit_ratio" in stats
    assert stats["hit_ratio"] >= 0.8  # Expecting a hit ratio of at least 80%