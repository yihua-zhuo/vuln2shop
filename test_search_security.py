import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': self.database,
        })
        self.client = self.app.test_client()

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(
            url, data={**data, 'csrf': token}, follow_redirects=True,
        )

    def test_unauthenticated_search_does_not_disclose_password_hashes(self):
        username = 'search-user-' + secrets.token_hex(8)
        password = secrets.token_urlsafe(24)
        self.post('/register', {'username': username, 'password': password})

        with sqlite3.connect(self.database) as db:
            row = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()
        self.assertIsNotNone(row, 'the test account must be present in the database')

        attack_input = "' UNION SELECT 999, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack_input})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            row[0], response.text,
            'unauthenticated search must not disclose password hashes',
        )


if __name__ == '__main__':
    unittest.main()
