import time
from flask import Flask, jsonify, request
from functools import wraps
from cachetools import TTLCache

app = Flask(__name__)

# Cache configurations
CACHE_CONFIG = {
    'restaurants': TTLCache(maxsize=100, ttl=600),  # 10 minutes
    'menu-items': TTLCache(maxsize=100, ttl=480),  # 8 minutes
    'restaurant-menus': TTLCache(maxsize=100, ttl=900),  # 15 minutes
    'search-results': TTLCache(maxsize=100, ttl=300)  # 5 minutes
}

# Decorator for caching
def cache_data(namespace):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache = CACHE_CONFIG[namespace]
            cache_key = str(request.args)  # Use request args as cache key
            if cache_key in cache:
                return jsonify(cache[cache_key]), 200
            result = func(*args, **kwargs)
            cache[cache_key] = result
            return jsonify(result), 200
        return wrapper
    return decorator

@app.route('/restaurants', methods=['GET'])
@cache_data('restaurants')
def get_restaurants():
    # Simulate fetching restaurant data
    time.sleep(1)  # Simulate delay
    return {"restaurants": ["Restaurant A", "Restaurant B", "Restaurant C"]}

@app.route('/menu-items', methods=['GET'])
@cache_data('menu-items')
def get_menu_items():
    # Simulate fetching menu items
    time.sleep(1)  # Simulate delay
    return {"menu_items": ["Pizza", "Burger", "Pasta"]}

@app.route('/restaurant-menus', methods=['GET'])
@cache_data('restaurant-menus')
def get_restaurant_menus():
    # Simulate fetching restaurant menu combinations
    time.sleep(1)  # Simulate delay
    return {"restaurant_menus": [{"restaurant": "Restaurant A", "menu": ["Pizza", "Salad"]}]}

@app.route('/search', methods=['GET'])
@cache_data('search-results')
def search():
    # Simulate search functionality
    query = request.args.get('query', '')
    time.sleep(1)  # Simulate delay
    return {"search_results": [f"Result for {query}"]}

@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats():
    stats = {namespace: len(cache) for namespace, cache in CACHE_CONFIG.items()}
    return jsonify(stats), 200

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_cache():
    CACHE_CONFIG['menu-items'].clear()
    return jsonify({"message": "Menu items cache cleared"}), 200

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    CACHE_CONFIG['search-results'].clear()
    return jsonify({"message": "Search results cache cleared"}), 200

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    # Simulate performance comparison
    return jsonify({"cached_time": "0.1s", "non_cached_time": "1s"}), 200

if __name__ == '__main__':
    app.run(debug=True)