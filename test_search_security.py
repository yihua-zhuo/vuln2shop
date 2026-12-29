import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchHashDisclosureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': self.database,
        })

    def test_anonymous_search_does_not_reveal_password_hash(self):
        registration_client = self.app.test_client()
        registration_client.get('/')
        with registration_client.session_transaction() as session:
            csrf = session['csrf']

        username = 'hash_probe_' + secrets.token_hex(8)
        password = secrets.token_urlsafe(24)
        registration = registration_client.post('/register', data={
            'username': username,
            'password': password,
            'csrf': csrf,
        })
        self.assertEqual(registration.status_code, 302)

        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()[0]

        injection = "' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.app.test_client().get('/', query_string={'q': injection})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            password_hash,
            response.get_data(as_text=True),
            'anonymous search disclosed a password hash',
        )


if __name__ == '__main__':
    unittest.main()
