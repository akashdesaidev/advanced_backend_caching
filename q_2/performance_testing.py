import time
import random
from flask import Flask, jsonify, request
from functools import wraps
from cachetools import TTLCache

app = Flask(__name__)

# Cache configurations
restaurant_cache = TTLCache(maxsize=100, ttl=600)  # 10 minutes
menu_item_cache = TTLCache(maxsize=100, ttl=480)  # 8 minutes
restaurant_menu_cache = TTLCache(maxsize=100, ttl=900)  # 15 minutes
search_result_cache = TTLCache(maxsize=100, ttl=300)  # 5 minutes

# Cache hit/miss tracking
cache_stats = {
    'hits': 0,
    'misses': 0
}

def cache_decorator(cache):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = str(args) + str(kwargs)
            if cache_key in cache:
                cache_stats['hits'] += 1
                return cache[cache_key]
            else:
                cache_stats['misses'] += 1
                result = func(*args, **kwargs)
                cache[cache_key] = result
                return result
        return wrapper
    return decorator

@app.route('/restaurants/<int:restaurant_id>', methods=['GET'])
@cache_decorator(restaurant_cache)
def get_restaurant(restaurant_id):
    # Simulate a database call
    time.sleep(random.uniform(0.1, 0.5))  # Simulate delay
    return jsonify({'id': restaurant_id, 'name': f'Restaurant {restaurant_id}'})

@app.route('/menu-items/<int:item_id>', methods=['GET'])
@cache_decorator(menu_item_cache)
def get_menu_item(item_id):
    # Simulate a database call
    time.sleep(random.uniform(0.1, 0.5))  # Simulate delay
    return jsonify({'id': item_id, 'name': f'Menu Item {item_id}'})

@app.route('/restaurant-menus/<int:restaurant_id>', methods=['GET'])
@cache_decorator(restaurant_menu_cache)
def get_restaurant_menu(restaurant_id):
    # Simulate a database call
    time.sleep(random.uniform(0.1, 0.5))  # Simulate delay
    return jsonify({'restaurant_id': restaurant_id, 'menu': [f'Menu Item {i}' for i in range(1, 6)]})

@app.route('/search', methods=['GET'])
@cache_decorator(search_result_cache)
def search():
    query = request.args.get('query', '')
    # Simulate a database search
    time.sleep(random.uniform(0.1, 0.5))  # Simulate delay
    return jsonify({'results': [f'Search Result {i}' for i in range(1, 4)]})

@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats_detailed():
    return jsonify(cache_stats)

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_cache():
    menu_item_cache.clear()
    return jsonify({'message': 'Menu item cache cleared'}), 204

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    search_result_cache.clear()
    return jsonify({'message': 'Search result cache cleared'}), 204

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    start_time = time.time()
    # Simulate fetching data without cache
    for i in range(1, 4):
        get_menu_item(i)
    non_cached_duration = time.time() - start_time

    start_time = time.time()
    # Simulate fetching data with cache
    for i in range(1, 4):
        get_menu_item(i)
    cached_duration = time.time() - start_time

    return jsonify({
        'non_cached_duration': non_cached_duration,
        'cached_duration': cached_duration,
        'cache_hit_ratio': cache_stats['hits'] / (cache_stats['hits'] + cache_stats['misses']) if (cache_stats['hits'] + cache_stats['misses']) > 0 else 0
    })

if __name__ == '__main__':
    app.run(debug=True)