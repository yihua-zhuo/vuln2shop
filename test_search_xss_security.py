import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.client = create_app(config).test_client()

    def test_search_query_is_not_reflected_as_raw_html(self):
        marker = '<marker>'
        response = self.client.get('/', query_string={'q': marker})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            marker,
            response.text,
            'search query was reflected as raw HTML',
        )


if __name__ == '__main__':
    unittest.main()
