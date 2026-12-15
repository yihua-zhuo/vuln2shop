import re
import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class ProductSearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(16),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_cannot_add_injected_rows_to_public_products(self):
        benign = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('咖啡豆', benign.text)

        marker = 'search-injection-marker'
        query = "%' UNION SELECT 0, 'search-injection-marker', 'marker', 0 -- "
        response = self.client.get('/', query_string={'q': query})
        self.assertIn(response.status_code, (200, 400))

        product_cards = re.findall(
            r'<article class="card">(.*?)</article>', response.text, re.DOTALL,
        )
        self.assertFalse(
            any(marker in card for card in product_cards),
            'SQL injection marker appeared in product results',
        )


if __name__ == '__main__':
    unittest.main()
