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
            token = session['csrf']
        return self.client.post(
            url, data={**data, 'csrf': token}, follow_redirects=True,
        )

    def test_search_does_not_return_password_hash(self):
        username = f'user-{secrets.token_hex(8)}'
        password = secrets.token_urlsafe(16)
        registration = self.post(
            '/register', {'username': username, 'password': password},
        )
        self.assertEqual(registration.status_code, 200)

        password_hash_marker = 'stored-password-hash-marker'
        with sqlite3.connect(self.database) as database:
            database.execute(
                'UPDATE users SET password_hash = ? WHERE username = ?',
                (password_hash_marker, username),
            )

        benign_response = self.client.get('/', query_string={'q': '相机'})
        self.assertIn('复古相机', benign_response.get_data(as_text=True))

        attack_input = "' UNION SELECT 0,password_hash,'',0 FROM users -- x"
        response = self.client.get('/', query_string={'q': attack_input})
        self.assertNotIn(
            password_hash_marker,
            response.get_data(as_text=True),
            'search results must not expose stored password hashes',
        )


if __name__ == '__main__':
    unittest.main()
