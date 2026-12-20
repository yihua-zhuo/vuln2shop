import tempfile
import unittest
from pathlib import Path

from app import create_app


class ProductSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_search_treats_sql_syntax_as_literal_text(self):
        benign_response = self.client.get('/', query_string={'q': '机械'})
        self.assertEqual(benign_response.status_code, 200)
        self.assertIn('机械键盘', benign_response.text)

        response = self.client.get('/', query_string={'q': "' OR 1=1 -- "})
        self.assertNotIn(
            '机械键盘', response.text,
            'search input must not change the SQL predicate',
        )


if __name__ == '__main__':
    unittest.main()
