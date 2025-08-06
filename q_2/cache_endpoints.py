from flask import Flask, jsonify, request
from flask_caching import Cache
import time

app = Flask(__name__)

# Configure cache
cache = Cache(app, config={
    'CACHE_TYPE': 'SimpleCache',
    'CACHE_DEFAULT_TIMEOUT': 300
})

# Cache time-to-live settings
CACHE_SETTINGS = {
    'restaurants': 600,  # 10 minutes
    'menu-items': 480,   # 8 minutes
    'restaurant-menus': 900,  # 15 minutes
    'search-results': 300  # 5 minutes
}

# In-memory cache statistics
cache_stats = {
    'hits': 0,
    'misses': 0,
    'data': {}
}

def cache_key(namespace, key):
    return f"{namespace}:{key}"

@app.route('/cache/stats/detailed', methods=['GET'])
def get_cache_stats():
    return jsonify(cache_stats)

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_cache():
    cache.clear()
    cache_stats['data']['menu-items'] = {}
    return jsonify({"message": "Menu items cache cleared."}), 204

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    cache.clear()
    cache_stats['data']['search-results'] = {}
    return jsonify({"message": "Search results cache cleared."}), 204

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    start_time = time.time()
    # Simulate a non-cached operation
    time.sleep(1)  # Simulate delay
    non_cached_time = time.time() - start_time

    start_time = time.time()
    # Simulate a cached operation
    time.sleep(0.1)  # Simulate delay
    cached_time = time.time() - start_time

    return jsonify({
        "non_cached_time": non_cached_time,
        "cached_time": cached_time
    })

@app.route('/restaurants/<int:restaurant_id>', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['restaurants'], query_string=True, key_prefix=lambda: cache_key('restaurants', request.view_args['restaurant_id']))
def get_restaurant(restaurant_id):
    # Simulate fetching restaurant data
    restaurant_data = {"id": restaurant_id, "name": "Sample Restaurant"}
    return jsonify(restaurant_data)

@app.route('/menu-items/<int:item_id>', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['menu-items'], query_string=True, key_prefix=lambda: cache_key('menu-items', request.view_args['item_id']))
def get_menu_item(item_id):
    # Simulate fetching menu item data
    menu_item_data = {"id": item_id, "name": "Sample Menu Item"}
    return jsonify(menu_item_data)

@app.route('/restaurant-menus/<int:restaurant_id>', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['restaurant-menus'], query_string=True, key_prefix=lambda: cache_key('restaurant-menus', request.view_args['restaurant_id']))
def get_restaurant_menu(restaurant_id):
    # Simulate fetching restaurant menu data
    restaurant_menu_data = {"restaurant_id": restaurant_id, "menu": ["Item 1", "Item 2"]}
    return jsonify(restaurant_menu_data)

@app.route('/search', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['search-results'], query_string=True, key_prefix=lambda: cache_key('search-results', request.args.get('query')))
def search():
    query = request.args.get('query')
    # Simulate fetching search results
    search_results = {"query": query, "results": ["Result 1", "Result 2"]}
    return jsonify(search_results)

if __name__ == '__main__':
    app.run(debug=True)