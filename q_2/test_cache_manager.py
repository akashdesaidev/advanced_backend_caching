import unittest
from cache_manager import CacheManager

class TestCacheManager(unittest.TestCase):

    def setUp(self):
        self.cache_manager = CacheManager()

    def test_cache_restaurant_data(self):
        restaurant_id = 1
        restaurant_data = {'name': 'Test Restaurant', 'location': 'Test Location'}
        self.cache_manager.cache_restaurant_data(restaurant_id, restaurant_data)
        
        # Verify that the restaurant data is cached
        cached_data = self.cache_manager.get_restaurant_data(restaurant_id)
        self.assertEqual(cached_data, restaurant_data)

    def test_cache_menu_items(self):
        menu_item_id = 1
        menu_item_data = {'name': 'Test Dish', 'price': 10.99}
        self.cache_manager.cache_menu_item(menu_item_id, menu_item_data)
        
        # Verify that the menu item is cached
        cached_item = self.cache_manager.get_menu_item(menu_item_id)
        self.assertEqual(cached_item, menu_item_data)

    def test_cache_restaurant_with_menu(self):
        restaurant_id = 1
        menu_items = [{'id': 1, 'name': 'Test Dish', 'price': 10.99}]
        self.cache_manager.cache_restaurant_with_menu(restaurant_id, menu_items)
        
        # Verify that the restaurant with menu is cached
        cached_menu = self.cache_manager.get_restaurant_with_menu(restaurant_id)
        self.assertEqual(cached_menu, menu_items)

    def test_cache_search_results(self):
        search_query = 'Test'
        search_results = [{'id': 1, 'name': 'Test Restaurant'}]
        self.cache_manager.cache_search_results(search_query, search_results)
        
        # Verify that the search results are cached
        cached_results = self.cache_manager.get_search_results(search_query)
        self.assertEqual(cached_results, search_results)

    def test_clear_menu_items_cache(self):
        menu_item_id = 1
        menu_item_data = {'name': 'Test Dish', 'price': 10.99}
        self.cache_manager.cache_menu_item(menu_item_id, menu_item_data)
        
        # Clear the menu items cache
        self.cache_manager.clear_menu_items_cache()
        
        # Verify that the cache is cleared
        cached_item = self.cache_manager.get_menu_item(menu_item_id)
        self.assertIsNone(cached_item)

    def test_clear_search_cache(self):
        search_query = 'Test'
        search_results = [{'id': 1, 'name': 'Test Restaurant'}]
        self.cache_manager.cache_search_results(search_query, search_results)
        
        # Clear the search cache
        self.cache_manager.clear_search_cache()
        
        # Verify that the cache is cleared
        cached_results = self.cache_manager.get_search_results(search_query)
        self.assertIsNone(cached_results)

    def test_cache_stats(self):
        self.cache_manager.cache_restaurant_data(1, {'name': 'Test Restaurant'})
        self.cache_manager.cache_menu_item(1, {'name': 'Test Dish'})
        
        # Get detailed cache stats
        stats = self.cache_manager.get_cache_stats()
        
        # Verify that stats are returned correctly
        self.assertIn('restaurants', stats)
        self.assertIn('menu-items', stats)

if __name__ == '__main__':
    unittest.main()