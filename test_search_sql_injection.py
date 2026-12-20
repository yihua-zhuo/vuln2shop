import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class ProductSearchSqlInjectionTest(unittest.TestCase):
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

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(url, data={**data, 'csrf': token}, follow_redirects=True)

    def test_public_search_cannot_read_account_records(self):
        username = 'search-canary-' + secrets.token_hex(8)
        password = secrets.token_urlsafe(24)
        registered = self.post('/register', {'username': username, 'password': password})
        self.assertIn('注册成功', registered.text)

        with sqlite3.connect(self.database) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
            ).fetchone()[0]

        benign = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('咖啡豆 500g', benign.text)

        attack = "x%' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack})
        self.assertEqual(response.status_code, 200)
        exposed_account_data = username in response.text or password_hash in response.text
        self.assertFalse(exposed_account_data, 'product search exposed private account data')


if __name__ == '__main__':
    unittest.main()
