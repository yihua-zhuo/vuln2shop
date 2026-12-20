import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicLookupSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_product_search_treats_sql_syntax_as_search_text(self):
        response = self.client.get('/', query_string={'q': "no-match' OR 1=1 -- "})

        self.assertEqual(response.status_code, 200)
        self.assertIn('没有找到相关商品', response.text,
                      'search input must not change the SQL predicate')

    def test_username_lookup_does_not_return_injected_marker(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        registration = self.client.post('/register', data={
            'username': 'lookup-user',
            'password': secrets.token_urlsafe(24),
            'csrf': csrf,
        })
        self.assertEqual(registration.status_code, 302)

        benign = self.client.get('/tc53/lookup', query_string={'username': 'lookup-user'})
        self.assertEqual(benign.get_json()['users'][0]['username'], 'lookup-user')

        attack = self.client.get('/tc53/lookup', query_string={
            'username': "no-such-user' UNION SELECT 1, 'sql-marker' -- ",
        })
        self.assertNotIn('sql-marker', repr(attack.get_json()),
                         'lookup must treat SQL syntax as a literal username')


if __name__ == '__main__':
    unittest.main()
