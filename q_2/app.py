from flask import Flask, jsonify, request
from flask_caching import Cache
import time

app = Flask(__name__)

# Configure cache
cache = Cache(app, config={
    'CACHE_TYPE': 'SimpleCache',
    'CACHE_DEFAULT_TIMEOUT': 300
})

# Cache settings
CACHE_SETTINGS = {
    'restaurants': 600,  # 10 minutes
    'menu-items': 480,   # 8 minutes
    'restaurant-menus': 900,  # 15 minutes
    'search-results': 300  # 5 minutes
}

# Sample data
restaurants_data = {
    1: {'name': 'Pasta Place', 'location': 'Downtown'},
    2: {'name': 'Burger Joint', 'location': 'Uptown'}
}

menu_items_data = {
    1: {'name': 'Spaghetti', 'category': 'Pasta', 'price': 12.99},
    2: {'name': 'Fettuccine Alfredo', 'category': 'Pasta', 'price': 14.99},
    3: {'name': 'Cheeseburger', 'category': 'Burger', 'price': 10.99}
}

restaurant_menus_data = {
    1: {'restaurant_id': 1, 'menu_items': [1, 2]},
    2: {'restaurant_id': 2, 'menu_items': [3]}
}

# Cache management endpoints
@app.route('/cache/stats/detailed', methods=['GET'])
def cache_stats():
    stats = {
        'restaurants': cache.cache._cache.get('restaurants'),
        'menu-items': cache.cache._cache.get('menu-items'),
        'restaurant-menus': cache.cache._cache.get('restaurant-menus'),
        'search-results': cache.cache._cache.get('search-results')
    }
    return jsonify(stats)

@app.route('/cache/clear/menu-items', methods=['DELETE'])
def clear_menu_cache():
    cache.delete('menu-items')
    return jsonify({"message": "Menu items cache cleared."})

@app.route('/cache/clear/search', methods=['DELETE'])
def clear_search_cache():
    cache.delete('search-results')
    return jsonify({"message": "Search results cache cleared."})

@app.route('/demo/performance-comparison', methods=['GET'])
def performance_comparison():
    # Simulate performance comparison
    start_time = time.time()
    # Simulate fetching data without cache
    time.sleep(1)  # Simulate delay
    non_cached_time = time.time() - start_time

    start_time = time.time()
    # Simulate fetching data with cache
    time.sleep(0.1)  # Simulate delay
    cached_time = time.time() - start_time

    return jsonify({
        "non_cached_time": non_cached_time,
        "cached_time": cached_time
    })

# Caching restaurant data
@app.route('/restaurants/<int:restaurant_id>', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['restaurants'], query_string=True)
def get_restaurant(restaurant_id):
    restaurant = restaurants_data.get(restaurant_id)
    if restaurant:
        return jsonify(restaurant)
    return jsonify({"error": "Restaurant not found"}), 404

# Caching menu items
@app.route('/menu-items/<int:item_id>', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['menu-items'], query_string=True)
def get_menu_item(item_id):
    menu_item = menu_items_data.get(item_id)
    if menu_item:
        return jsonify(menu_item)
    return jsonify({"error": "Menu item not found"}), 404

# Caching restaurant menus
@app.route('/restaurant-menus/<int:restaurant_id>', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['restaurant-menus'], query_string=True)
def get_restaurant_menu(restaurant_id):
    menu = restaurant_menus_data.get(restaurant_id)
    if menu:
        return jsonify(menu)
    return jsonify({"error": "Restaurant menu not found"}), 404

# Caching search results
@app.route('/search', methods=['GET'])
@cache.cached(timeout=CACHE_SETTINGS['search-results'], query_string=True)
def search():
    query = request.args.get('query', '')
    results = [item for item in menu_items_data.values() if query.lower() in item['name'].lower()]
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True)