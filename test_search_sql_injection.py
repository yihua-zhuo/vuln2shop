import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_anonymous_search_does_not_expose_user_records(self):
        username = 'public-search-account-marker'
        self.client.get('/register')
        with self.client.session_transaction() as session:
            csrf_token = session['csrf']
        registration = self.client.post('/register', data={
            'csrf': csrf_token,
            'username': username,
            'password': secrets.token_urlsafe(24),
        }, follow_redirects=True)
        self.assertIn('注册成功', registration.text)

        attack_query = (
            "%' UNION SELECT 2147483647, username, password_hash, 0 FROM users --"
        )
        response = self.client.get('/', query_string={'q': attack_query})

        self.assertFalse(
            username in response.text,
            'account username leaked into public search results',
        )


if __name__ == '__main__':
    unittest.main()
