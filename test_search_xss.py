import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = {'TESTING': True, 'SECRET_KEY': secrets.token_hex(32),
                       'DATABASE': str(Path(self.tmp.name) / 'shop.db')}
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def test_search_query_does_not_render_html(self):
        response = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('咖啡豆 500g', response.text)

        query = '<b>marker</b>'
        response = self.client.get('/', query_string={'q': query})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            query, response.text,
            'Search query must not introduce raw HTML into the page',
        )


if __name__ == '__main__':
    unittest.main()
