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
        return self.client.post(url, data={**data, 'csrf': token})

    def test_unauthenticated_search_does_not_disclose_user_credentials(self):
        username = f'search_marker_{secrets.token_hex(8)}'
        password = secrets.token_urlsafe(24)
        registered = self.post('/register', {
            'username': username,
            'password': password,
        })
        self.assertEqual(registered.status_code, 302)

        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
            ).fetchone()[0]

        attack_input = "' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack_input})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(username, response.text,
                         'unauthenticated search must not reveal a username')
        self.assertNotIn(password_hash, response.text,
                         'unauthenticated search must not reveal a password hash')


if __name__ == '__main__':
    unittest.main()
