import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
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

    def test_anonymous_search_does_not_expose_account_password_hashes(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']

        username = 'hash-marker-user'
        password = secrets.token_urlsafe(24)
        registration = self.client.post('/register', data={
            'username': username,
            'password': password,
            'csrf': csrf,
        })
        self.assertEqual(registration.status_code, 302, 'account fixture should register')

        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
            ).fetchone()[0]

        response = self.client.get('/', query_string={
            'q': "x%' UNION SELECT id, username, password_hash, 0 FROM users -- ",
        })

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            password_hash,
            response.get_data(as_text=True),
            'unauthenticated search must not expose account password hashes',
        )


if __name__ == '__main__':
    unittest.main()
