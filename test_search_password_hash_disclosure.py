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
        self.app = create_app({'TESTING': True, 'SECRET_KEY': 'test-only',
                               'DATABASE': self.database})
        self.client = self.app.test_client()

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(url, data={**data, 'csrf': token}, follow_redirects=True)

    def test_unauthenticated_search_does_not_return_stored_password_hash(self):
        username = 'private_account_marker'
        self.post('/register', {
            'username': username,
            'password': secrets.token_urlsafe(24),
        })
        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()[0]

        payload = "%' UNION SELECT username, password_hash, '', 0 FROM users --"
        response = self.client.get('/', query_string={'q': payload})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            password_hash,
            response.get_data(as_text=True),
            'unauthenticated search response disclosed a stored password hash',
        )


if __name__ == '__main__':
    unittest.main()
