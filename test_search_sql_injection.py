import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {'TESTING': True, 'SECRET_KEY': 'test-only',
                  'DATABASE': str(Path(self.tmp.name) / 'shop.db')}
        self.client = create_app(config).test_client()

    def test_search_input_cannot_query_user_table(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        response = self.client.post(
            '/register',
            data={'username': 'search_oracle_probe',
                  'password': secrets.token_urlsafe(18), 'csrf': csrf},
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)

        benign = self.client.get('/', query_string={'q': 'no-such-product'})
        self.assertIn('没有找到相关商品', benign.get_data(as_text=True))

        query = "' OR EXISTS (SELECT 1 FROM users WHERE username='search_oracle_probe') --"
        response = self.client.get('/', query_string={'q': query})
        self.assertNotIn(
            '复古相机', response.get_data(as_text=True),
            'search input changed the SQL result set',
        )


if __name__ == '__main__':
    unittest.main()
