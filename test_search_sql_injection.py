import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSQLInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': self.database,
        })
        self.client = self.app.test_client()

    def test_search_does_not_render_user_password_hash(self):
        username_marker = 'search-user-' + secrets.token_hex(8)
        password_hash_marker = 'hash-marker-' + secrets.token_hex(16)
        with sqlite3.connect(self.database) as database:
            database.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                (username_marker, password_hash_marker),
            )

        query = (
            "%' UNION SELECT 999999, username, password_hash, 0 FROM users "
            f"WHERE username='{username_marker}'--"
        )
        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            password_hash_marker in response.text,
            'search results must not disclose password hashes',
        )


if __name__ == '__main__':
    unittest.main()
