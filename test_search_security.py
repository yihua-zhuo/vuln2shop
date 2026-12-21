import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionSecurityTest(unittest.TestCase):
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

    def test_unauthenticated_search_does_not_disclose_password_hash(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']

        username = 'search-hash-disclosure-marker'
        password = secrets.token_urlsafe(24)
        registration = self.client.post(
            '/register',
            data={
                'username': username,
                'password': password,
                'csrf': csrf,
            },
        )
        self.assertEqual(registration.status_code, 302)

        with sqlite3.connect(self.config['DATABASE']) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()[0]

        payload = "' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': payload})
        self.assertEqual(response.status_code, 200)
        if password_hash in response.get_data(as_text=True):
            self.fail('search results must not disclose stored password hashes')


if __name__ == '__main__':
    unittest.main()
