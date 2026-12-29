import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicCatalogSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': database,
        })

        registration_client = self.app.test_client()
        registration_client.get('/')
        with registration_client.session_transaction() as session:
            csrf = session['csrf']
        username = f'account_marker_{secrets.token_hex(8)}'
        password = secrets.token_urlsafe(24)
        registration = registration_client.post('/register', data={
            'csrf': csrf,
            'username': username,
            'password': password,
        })
        self.assertEqual(registration.status_code, 302)

        with sqlite3.connect(database) as db:
            row = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()
        self.assertIsNotNone(row)
        self.password_hash = row[0]
        self.username = username
        self.client = self.app.test_client()

    def test_public_search_does_not_expose_account_password_hash(self):
        injected_search = "%' UNION SELECT 0, username, password_hash, 0 FROM users -- "

        response = self.client.get('/', query_string={'q': injected_search})

        self.assertEqual(response.status_code, 200)
        body = response.get_data(as_text=True)
        self.assertFalse(
            self.password_hash in body,
            'public catalog search rendered an account password hash',
        )
        self.assertFalse(
            self.username in body,
            'public catalog search rendered a private account name',
        )


if __name__ == '__main__':
    unittest.main()
