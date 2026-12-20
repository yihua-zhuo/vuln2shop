import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchPasswordHashDisclosureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({'TESTING': True, 'DATABASE': self.database})
        self.client = self.app.test_client()

    def post(self, url, data=None):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(
            url, data={**(data or {}), 'csrf': token}, follow_redirects=True,
        )

    def test_unauthenticated_search_does_not_disclose_password_hash(self):
        password = secrets.token_urlsafe(18)
        self.post('/register', {'username': 'search-hash-marker', 'password': password})
        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?',
                ('search-hash-marker',),
            ).fetchone()[0]

        attack = "%' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack})

        self.assertEqual(response.status_code, 200)
        response_text = response.get_data(as_text=True)
        if password_hash in response_text:
            self.fail('password hash leaked in public search response')


if __name__ == '__main__':
    unittest.main()
