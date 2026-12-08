import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchReflectedXssTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_search_query_is_not_rendered_as_html(self):
        benign_response = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(benign_response.status_code, 200)
        self.assertIn('搜索关键词：咖啡', benign_response.text)

        marker = '<em>search-marker</em>'
        response = self.client.get('/', query_string={'q': marker})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(marker, response.text)


if __name__ == '__main__':
    unittest.main()
