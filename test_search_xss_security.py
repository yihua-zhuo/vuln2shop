import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_query_is_not_rendered_as_html(self):
        marker = '<xss-marker>'

        response = self.client.get('/', query_string={'q': marker})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            marker in response.get_data(as_text=True),
            'search query must be HTML-escaped',
        )


if __name__ == '__main__':
    unittest.main()
