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
        self.database = str(Path(self.tmp.name) / 'shop.db')
        app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': self.database,
        })
        self.client = app.test_client()

    def test_public_search_does_not_disclose_password_hashes(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']

        username = 'search-fixture-' + secrets.token_hex(8)
        password = secrets.token_urlsafe(24)
        registration = self.client.post('/register', data={
            'username': username,
            'password': password,
            'csrf': csrf,
        })
        self.assertEqual(registration.status_code, 302)

        with sqlite3.connect(self.database) as db:
            row = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
            ).fetchone()
        self.assertIsNotNone(row)
        password_hash = row[0]

        attack_input = "%' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack_input})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            password_hash in response.get_data(as_text=True),
            'public search exposed a stored password hash',
        )


if __name__ == '__main__':
    unittest.main()
