import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = app.test_client()

    def test_search_input_cannot_add_a_product_row(self):
        benign = self.client.get('/', query_string={'q': 'no-match-xyz'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('没有找到相关商品', benign.text)

        marker = 'search-security-marker'
        query = f"' UNION SELECT 999, '{marker}', '{marker}', 0 -- "
        response = self.client.get('/', query_string={'q': query})

        self.assertNotIn(f'<h2>{marker}</h2>', response.text)


if __name__ == '__main__':
    unittest.main()
