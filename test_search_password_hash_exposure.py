import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app
from werkzeug.security import generate_password_hash


class SearchPasswordHashExposureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        database = str(Path(self.tmp.name) / 'shop.db')
        app = create_app({'TESTING': True, 'DATABASE': database})
        self.client = app.test_client()

        self.password_hash = generate_password_hash(secrets.token_urlsafe(24))
        username = 'search-test-' + secrets.token_hex(8)
        with sqlite3.connect(database) as db:
            db.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                (username, self.password_hash),
            )

    def test_public_search_does_not_render_user_password_hashes(self):
        normal_response = self.client.get('/', query_string={'q': '咖啡'})
        self.assertIn('咖啡豆 500g', normal_response.get_data(as_text=True))

        attack_input = "no-match%' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack_input})
        self.assertNotIn(
            self.password_hash,
            response.get_data(as_text=True),
            'public search must not expose password hashes',
        )


if __name__ == '__main__':
    unittest.main()
