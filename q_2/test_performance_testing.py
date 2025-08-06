import unittest
import time
from cache_system import Cache, CacheManager

class TestPerformanceTesting(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        cls.cache_manager = CacheManager()
        cls.cache = Cache()
        cls.cache_manager.add_cache('restaurants', 600)  # 10 minutes
        cls.cache_manager.add_cache('menu-items', 480)   # 8 minutes
        cls.cache_manager.add_cache('restaurant-menus', 900)  # 15 minutes
        cls.cache_manager.add_cache('search-results', 300)  # 5 minutes

    def test_cache_warming(self):
        # Simulate warming the cache
        self.cache.set('restaurants:1', {'name': 'Restaurant A', 'location': 'Location A'})
        self.cache.set('menu-items:1', {'name': 'Pizza', 'price': 10})
        self.cache.set('restaurant-menus:1', {'restaurant_id': 1, 'menu_items': [1]})
        
        # Check if cache is warmed
        self.assertEqual(self.cache.get('restaurants:1')['name'], 'Restaurant A')
        self.assertEqual(self.cache.get('menu-items:1')['name'], 'Pizza')
        self.assertEqual(self.cache.get('restaurant-menus:1')['restaurant_id'], 1)

    def test_cache_hit_miss_ratio(self):
        # Simulate cache hits and misses
        self.cache.set('restaurants:2', {'name': 'Restaurant B', 'location': 'Location B'})
        self.assertIsNotNone(self.cache.get('restaurants:2'))  # Cache hit
        self.cache_manager.track_cache_hit('restaurants')
        
        self.assertIsNone(self.cache.get('restaurants:3'))  # Cache miss
        self.cache_manager.track_cache_miss('restaurants')
        
        hit_ratio = self.cache_manager.get_cache_hit_ratio('restaurants')
        self.assertEqual(hit_ratio, 0.5)  # 1 hit, 1 miss

    def test_cache_memory_usage(self):
        # Simulate memory usage tracking
        initial_memory = self.cache_manager.get_memory_usage()
        self.cache.set('restaurants:4', {'name': 'Restaurant C', 'location': 'Location C'})
        new_memory = self.cache_manager.get_memory_usage()
        
        self.assertGreater(new_memory, initial_memory)

    def test_performance_comparison(self):
        # Simulate performance comparison
        start_time = time.time()
        # Simulate a non-cached operation
        time.sleep(1)  # Simulate delay
        non_cached_duration = time.time() - start_time
        
        start_time = time.time()
        # Simulate a cached operation
        self.cache.set('restaurants:5', {'name': 'Restaurant D', 'location': 'Location D'})
        cached_result = self.cache.get('restaurants:5')
        cached_duration = time.time() - start_time
        
        self.assertLess(cached_duration, non_cached_duration)

    @classmethod
    def tearDownClass(cls):
        cls.cache.clear_all()

if __name__ == '__main__':
    unittest.main()