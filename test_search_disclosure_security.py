import secrets
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchDisclosureSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.client = create_app(config).test_client()

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(
            url,
            data={**data, 'csrf': token},
            follow_redirects=True,
        )

    def test_anonymous_search_does_not_disclose_user_records(self):
        marker = f'm-{secrets.token_hex(12)}'
        registration = self.post('/register', {
            'username': marker,
            'password': secrets.token_urlsafe(18),
        })
        self.assertEqual(registration.status_code, 200)
        self.assertIn('注册成功', registration.text)

        response = self.client.get('/', query_string={
            'q': "x%' UNION SELECT id, username, password_hash, 1 FROM users -- ",
        })

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            marker,
            response.text,
            'anonymous search must not disclose user records',
        )


if __name__ == '__main__':
    unittest.main()
