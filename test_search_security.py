import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(self.config)
        self.client = self.app.test_client()
        self.hash_marker = 'STORED_HASH_CANARY'
        with sqlite3.connect(self.config['DATABASE']) as db:
            db.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                ('canary-user', self.hash_marker),
            )

    def test_public_search_does_not_expose_stored_password_hashes(self):
        ordinary_response = self.client.get('/')
        self.assertNotIn(self.hash_marker, ordinary_response.text)

        query = "x%' UNION SELECT 0, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': query})

        self.assertFalse(
            self.hash_marker in response.text,
            'search must not expose stored password hashes',
        )


if __name__ == '__main__':
    unittest.main()
