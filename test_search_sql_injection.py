import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSqlInjectionTest(unittest.TestCase):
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

    def csrf_token(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            return session['csrf']

    def test_search_does_not_return_user_records(self):
        username = 'search_marker_' + secrets.token_hex(8)
        password = secrets.token_urlsafe(18)
        registration = self.client.post('/register', data={
            'csrf': self.csrf_token(),
            'username': username,
            'password': password,
        })
        self.assertEqual(registration.status_code, 302)

        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()[0]

        benign_response = self.client.get('/', query_string={'q': '相机'})
        self.assertIn('复古相机', benign_response.text)

        attack_input = "' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack_input})

        self.assertNotIn(username, response.text)
        self.assertNotIn(password_hash, response.text)


if __name__ == '__main__':
    unittest.main()
