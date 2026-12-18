import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from app import create_app


class ProductSearchTest(unittest.TestCase):
    def test_apostrophes_in_public_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            database = str(Path(tmp) / 'shop.db')
            app = create_app({'TESTING': True, 'DATABASE': database})
            with closing(sqlite3.connect(database)) as db:
                with db:
                    db.execute('INSERT INTO products (name, description, price_cents) '
                               'VALUES (?, ?, ?)', ("Chef's apron", 'Canvas marker', 500))
            client = app.test_client()
            self.assertIn('Canvas marker', client.get('/', query_string={'q': 'Chef'}).text)

            response = client.get('/', query_string={'q': "Chef''s"})
            self.assertIn(response.status_code, (200, 400, 422))
            self.assertNotIn('Canvas marker', response.text,
                             'Two apostrophes matched a single apostrophe')
