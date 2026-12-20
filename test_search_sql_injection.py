import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSQLInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {'TESTING': True, 'SECRET_KEY': 'test-only',
                  'DATABASE': str(Path(self.tmp.name) / 'shop.db')}
        self.app = create_app(config)
        self.client = self.app.test_client()

    def post(self, url, data=None):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(url, data={**(data or {}), 'csrf': token},
                                follow_redirects=True)

    def test_search_does_not_return_user_rows(self):
        benign = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('复古相机', benign.text)

        registered = self.post('/register', {
            'username': 'search_marker_account',
            'password': 'password123',
        })
        self.assertEqual(registered.status_code, 200)

        injected = self.client.get('/', query_string={
            'q': "%' UNION SELECT id, username, password_hash, 0 FROM users --",
        })
        self.assertEqual(injected.status_code, 200)
        self.assertNotIn('search_marker_account', injected.text)


if __name__ == '__main__':
    unittest.main()
