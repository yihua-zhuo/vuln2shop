import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(
            url, data={**data, 'csrf': token}, follow_redirects=True,
        )

    def test_public_search_does_not_add_rows_from_users_table(self):
        username = f'search-user-{secrets.token_hex(8)}'
        password = secrets.token_urlsafe(24)
        registration = self.post('/register', {
            'username': username,
            'password': password,
        })
        self.assertIn('注册成功，请登录。', registration.text)

        marker = 'search-injection-marker'
        query = f"%' UNION SELECT 999, '{marker}', 'fixture', 0 FROM users -- "
        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            f'<h2>{marker}</h2>', response.text,
            'search should not add rows from the query',
        )


if __name__ == '__main__':
    unittest.main()
