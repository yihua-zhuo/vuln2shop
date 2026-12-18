import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()
        db = sqlite3.connect(config['DATABASE'])
        self.addCleanup(db.close)
        with db:
            db.execute('INSERT INTO products (name, description, price_cents) VALUES (?, ?, ?)',
                       ('Travel mug', "Maker's edition", 100))

    def test_search_treats_apostrophes_literally(self):
        control = self.client.get('/', query_string={'q': 'Maker'})
        self.assertIn('Travel mug', control.text)

        response = self.client.get('/', query_string={'q': "Maker''s"})
        self.assertIn(response.status_code, (200, 400, 422))
        self.assertNotIn('Travel mug', response.text,
                         'Search interpreted doubled apostrophes as one')


if __name__ == '__main__':
    unittest.main()
