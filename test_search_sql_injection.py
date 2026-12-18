import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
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

    def test_search_input_cannot_add_rows_to_public_catalog(self):
        query = "not-a-match%' UNION SELECT 999, 'injected-row-marker', 'safe test description', 0 -- "

        response = self.client.get('/', query_string={'q': query})

        self.assertIn(response.status_code, (200, 400))
        card_count = response.text.count('<article class="card">')
        self.assertEqual(
            card_count,
            0,
            'SQL search input must not create product rows',
        )


if __name__ == '__main__':
    unittest.main()
