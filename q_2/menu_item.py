import time
import json
from functools import wraps
from typing import Any, Dict, List, Optional

class Cache:
    def __init__(self):
        self.store: Dict[str, Dict[str, Any]] = {}
        self.ttl: Dict[str, int] = {}

    def set(self, key: str, value: Any, ttl: int):
        self.store[key] = {
            'value': value,
            'expires_at': time.time() + ttl
        }
        self.ttl[key] = ttl

    def get(self, key: str) -> Optional[Any]:
        if key in self.store:
            if time.time() < self.store[key]['expires_at']:
                return self.store[key]['value']
            else:
                self.delete(key)
        return None

    def delete(self, key: str):
        if key in self.store:
            del self.store[key]
            del self.ttl[key]

    def clear_namespace(self, namespace: str):
        keys_to_delete = [key for key in self.store if key.startswith(namespace)]
        for key in keys_to_delete:
            self.delete(key)

    def stats(self) -> Dict[str, Any]:
        return {
            'total_items': len(self.store),
            'namespaces': {key.split(':')[0]: 0 for key in self.store},
            'ttl': self.ttl
        }

cache = Cache()

def cache_decorator(namespace: str, ttl: int):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = f"{namespace}:{json.dumps(args)}:{json.dumps(kwargs)}"
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                return cached_result
            result = func(*args, **kwargs)
            cache.set(cache_key, result, ttl)
            return result
        return wrapper
    return decorator

class MenuItem:
    def __init__(self, name: str, price: float, category: str, dietary_preferences: List[str]):
        self.name = name
        self.price = price
        self.category = category
        self.dietary_preferences = dietary_preferences

    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'price': self.price,
            'category': self.category,
            'dietary_preferences': self.dietary_preferences
        }

@cache_decorator(namespace='menu-items', ttl=480)  # 8 minutes
def get_menu_item(item_id: int) -> Optional[MenuItem]:
    # Simulate fetching from a database
    menu_items_db = {
        1: MenuItem("Margherita Pizza", 8.99, "Pizza", ["vegetarian"]),
        2: MenuItem("Caesar Salad", 7.99, "Salad", ["vegetarian"]),
        3: MenuItem("Grilled Chicken", 12.99, "Main Course", []),
    }
    return menu_items_db.get(item_id)

@cache_decorator(namespace='search-results', ttl=300)  # 5 minutes
def search_menu_items(query: str) -> List[MenuItem]:
    # Simulate searching in a database
    all_items = [
        MenuItem("Margherita Pizza", 8.99, "Pizza", ["vegetarian"]),
        MenuItem("Caesar Salad", 7.99, "Salad", ["vegetarian"]),
        MenuItem("Grilled Chicken", 12.99, "Main Course", []),
    ]
    return [item for item in all_items if query.lower() in item.name.lower()]

def clear_menu_item_cache():
    cache.clear_namespace('menu-items')

def clear_search_cache():
    cache.clear_namespace('search-results')

def get_cache_stats() -> Dict[str, Any]:
    return cache.stats()