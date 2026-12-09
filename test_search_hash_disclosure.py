import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchHashDisclosureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({'TESTING': True, 'DATABASE': self.database})
        self.client = self.app.test_client()
        self.username_marker = 'search-account-marker'
        self.hash_marker = 'synthetic-password-hash-marker'
        with sqlite3.connect(self.database) as db:
            db.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                (self.username_marker, self.hash_marker),
            )

    def test_search_does_not_disclose_stored_password_hash(self):
        query = "' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        if self.hash_marker in body:
            self.fail('search response leaked a stored password hash')


if __name__ == '__main__':
    unittest.main()
