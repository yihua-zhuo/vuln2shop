import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = Path(self.tmp.name) / 'shop.db'
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(self.database),
        })
        self.client = self.app.test_client()

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        return self.client.post(
            url,
            data={**data, 'csrf': csrf},
            follow_redirects=True,
        )

    def test_unauthenticated_search_does_not_expose_password_hashes(self):
        username = 'search-marker-' + secrets.token_hex(8)
        password = secrets.token_urlsafe(24)
        self.assertEqual(
            self.post('/register', {'username': username, 'password': password}).status_code,
            200,
        )

        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
            ).fetchone()[0]

        ordinary_search = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(ordinary_search.status_code, 200)
        self.assertIn('咖啡豆', ordinary_search.get_data(as_text=True))

        injection = "' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': injection})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            password_hash in response.get_data(as_text=True),
            'public product search exposed a customer password hash',
        )


if __name__ == '__main__':
    unittest.main()
