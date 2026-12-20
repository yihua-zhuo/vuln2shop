import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_public_search_renders_term_as_text(self):
        markup = '<b>search-marker</b>'

        response = self.client.get('/', query_string={'q': markup})
        body = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertFalse(markup in body, 'search term rendered as raw HTML')


if __name__ == '__main__':
    unittest.main()
