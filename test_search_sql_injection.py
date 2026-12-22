import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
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

    def test_anonymous_search_does_not_display_a_user_password_hash(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        self.client.post('/register', data={
            'username': 'victim',
            'password': secrets.token_urlsafe(18),
            'csrf': csrf,
        })

        db = sqlite3.connect(self.database)
        try:
            stored_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', ('victim',)
            ).fetchone()[0]
        finally:
            db.close()

        injected_term = (
            "' AND 0 UNION SELECT id, username, password_hash, 0 "
            'FROM users -- '
        )
        response = self.client.get('/', query_string={'q': injected_term})
        self.assertFalse(
            stored_hash in response.text,
            'anonymous search exposed a stored password hash',
        )

        ordinary = self.client.get('/', query_string={'q': '相机'})
        self.assertIn('复古相机', ordinary.text)


if __name__ == '__main__':
    unittest.main()
