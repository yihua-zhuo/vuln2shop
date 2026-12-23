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
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

        username = 'search-regression-user'
        password = secrets.token_urlsafe(24)
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        self.client.post('/register', data={
            'username': username,
            'password': password,
            'csrf': csrf,
        }, follow_redirects=True)

        with sqlite3.connect(config['DATABASE']) as db:
            row = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
            ).fetchone()
        self.password_hash = row[0]

    def test_unauthenticated_search_does_not_render_stored_password_hash(self):
        response = self.client.get('/', query_string={
            'q': "' UNION SELECT 0, username, password_hash, 0 FROM users --",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            self.password_hash in response.get_data(as_text=True),
            'unauthenticated search exposed a stored password hash',
        )


if __name__ == '__main__':
    unittest.main()
