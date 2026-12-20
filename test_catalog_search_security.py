import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class CatalogSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = Path(self.tmp.name) / 'shop.db'
        self.app = create_app({'TESTING': True, 'DATABASE': str(self.database)})
        self.client = self.app.test_client()

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(url, data={**data, 'csrf': token})

    def test_public_catalog_search_does_not_disclose_password_hashes(self):
        username = f'test-{secrets.token_hex(8)}'
        password = secrets.token_urlsafe(24)
        registration = self.post('/register', {'username': username, 'password': password})
        self.assertEqual(registration.status_code, 302)

        with sqlite3.connect(self.database) as db:
            row = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()
        self.assertIsNotNone(row)
        password_hash = row[0]

        injection = "%' UNION SELECT id, username, password_hash, id FROM users -- "
        response = self.client.get('/', query_string={'q': injection})

        self.assertFalse(
            password_hash in response.get_data(as_text=True),
            'public catalog search disclosed a password hash',
        )
