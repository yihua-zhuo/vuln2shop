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

    def test_public_search_does_not_expose_stored_password_hash(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']

        self.client.post('/register', data={
            'username': 'search-test-user',
            'password': secrets.token_urlsafe(18),
            'csrf': csrf,
        })
        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?',
                ('search-test-user',),
            ).fetchone()[0]

        benign = self.client.get('/', query_string={'q': '咖啡'})
        self.assertIn('咖啡豆', benign.get_data(as_text=True))

        attack = "%' UNION SELECT 0, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack})

        self.assertFalse(
            password_hash in response.get_data(as_text=True),
            'public product search must not expose stored password hashes',
        )


if __name__ == '__main__':
    unittest.main()
