import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from app import create_app


class SearchLiteralTest(unittest.TestCase):
    def test_description_quotes_are_literal(self):
        with tempfile.TemporaryDirectory() as tmp:
            database = str(Path(tmp) / 'shop.db')
            app = create_app({'TESTING': True, 'DATABASE': database})
            with closing(sqlite3.connect(database)) as db:
                with db:
                    db.execute('INSERT INTO products (description, name, price_cents) '
                               'VALUES (?, ?, ?)', ("Owner's edition", 'Notebook marker', 500))
            client = app.test_client()
            self.assertIn('Notebook marker', client.get('/', query_string={'q': 'Owner'}).text)

            response = client.get('/', query_string={'q': "Owner''s"})
            self.assertIn(response.status_code, (200, 400, 422))
            self.assertNotIn('Notebook marker', response.text,
                             'Two apostrophes matched a single apostrophe')
