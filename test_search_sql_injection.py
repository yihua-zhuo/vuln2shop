import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_public_search_does_not_return_user_table_values(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']

        username = 'search-user-marker'
        registration = self.client.post(
            '/register',
            data={
                'username': username,
                'password': secrets.token_urlsafe(18),
                'csrf': csrf,
            },
        )
        self.assertEqual(registration.status_code, 302)

        payload = "' UNION SELECT id, username, '', 0 FROM users -- "
        response = self.client.get('/', query_string={'q': payload})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(username, response.text)


if __name__ == '__main__':
    unittest.main()
