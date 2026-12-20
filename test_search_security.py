import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': self.database,
        })
        self.client = self.app.test_client()

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(url, data={**data, 'csrf': token}, follow_redirects=True)

    def test_public_search_does_not_expose_password_hashes(self):
        username = 'search_hash_probe'
        self.post('/register', {'username': username, 'password': 'password123'})
        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()[0]

        injection = "%' UNION SELECT id, username, password_hash, 0 FROM users --"
        response = self.client.get('/', query_string={'q': injection})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            password_hash in response.text,
            'password hash exposed in public search response',
        )


if __name__ == '__main__':
    unittest.main()
