import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class TestSearchOutputEscaping(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_query_is_escaped_in_results(self):
        marker = '<marker>'
        response = self.client.get('/', query_string={'q': marker})

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            '搜索关键词：&lt;marker&gt;',
            response.get_data(as_text=True),
            'search query should be HTML-escaped',
        )


if __name__ == '__main__':
    unittest.main()
