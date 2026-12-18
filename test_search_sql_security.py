import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.client = create_app(config).test_client()
        db = sqlite3.connect(config['DATABASE'])
        self.addCleanup(db.close)
        with db:
            db.execute(
                'INSERT INTO products (name, description, price_cents) VALUES (?, ?, ?)',
                ('Search marker', "Baker's", 100),
            )

    def test_search_preserves_apostrophes(self):
        control = self.client.get('/', query_string={'q': 'Baker'})
        self.assertIn('Search marker', control.text)

        response = self.client.get('/', query_string={'q': "Baker''s"})
        self.assertNotIn('Search marker', response.text,
                         'Search interpreted two apostrophes as one')


if __name__ == '__main__':
    unittest.main()
