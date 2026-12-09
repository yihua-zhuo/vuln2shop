import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssTest(unittest.TestCase):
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

    def test_search_term_is_escaped_in_results(self):
        marker = '<b>x</b>'
        response = self.client.get('/', query_string={'q': marker})

        self.assertNotIn(marker, response.text,
                         'search term must not appear as raw HTML')


if __name__ == '__main__':
    unittest.main()
