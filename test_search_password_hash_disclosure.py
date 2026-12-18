import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class AnonymousSearchPasswordHashDisclosureTest(unittest.TestCase):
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

    def test_anonymous_search_does_not_render_user_records(self):
        username = 'union_probe_user'
        password = secrets.token_urlsafe(24)

        self.client.get('/register')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        registration = self.client.post('/register', data={
            'username': username,
            'password': password,
            'csrf': csrf,
        })
        self.assertEqual(registration.status_code, 302)

        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()[0]

        benign = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('咖啡豆 500g', benign.text)

        attack = "x%' UNION SELECT id, username, password_hash, 0 FROM users/*"
        response = self.client.get('/', query_string={'q': attack})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            password_hash, response.text,
            'anonymous search exposed a stored password hash',
        )
        self.assertNotIn(
            username, response.text,
            'anonymous search exposed a stored username',
        )


if __name__ == '__main__':
    unittest.main()
