import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSQLInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_search_input_cannot_add_rows_to_results(self):
        benign = self.client.get('/', query_string={'q': '相机'})
        self.assertIn('复古相机', benign.text)

        username = 'search-test-user'
        password = secrets.token_urlsafe(18)
        self.client.get('/register')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        registered = self.client.post('/register', data={
            'username': username,
            'password': password,
            'csrf': csrf,
        }, follow_redirects=True)
        self.assertIn('注册成功，请登录。', registered.text)

        with sqlite3.connect(self.app.config['DATABASE']) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()[0]

        payload = (
            "%' UNION SELECT id, username, password_hash, 1 FROM users "
            "WHERE username = 'search-test-user' --"
        )
        response = self.client.get('/', query_string={'q': payload})

        self.assertNotIn(
            password_hash,
            response.text,
            'Stored password hash appeared in public search response',
        )


if __name__ == '__main__':
    unittest.main()
