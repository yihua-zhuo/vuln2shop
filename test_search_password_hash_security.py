"""Public product searches must not expose account password hashes."""

import secrets
import sqlite3
from pathlib import Path
import tempfile
import unittest

from app import create_app
from werkzeug.security import generate_password_hash


class SearchPasswordHashSecurityTest(unittest.TestCase):
    def test_unauthenticated_search_does_not_render_user_password_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / 'shop.db'
            app = create_app({
                'TESTING': True,
                'DATABASE': str(database),
            })
            password_hash = generate_password_hash(secrets.token_urlsafe(24))
            with sqlite3.connect(database) as connection:
                connection.execute(
                    'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                    ('search-user-marker', password_hash),
                )

            with app.test_client() as client:
                ordinary = client.get('/', query_string={'q': '咖啡'})
                self.assertIn('咖啡豆', ordinary.get_data(as_text=True))

                response = client.get(
                    '/',
                    query_string={
                        'q': "' UNION SELECT username, password_hash, 0, 0 FROM users -- "
                    },
                )
                self.assertNotIn(
                    password_hash,
                    response.get_data(as_text=True),
                    'Unauthenticated product search exposed a user password hash',
                )


if __name__ == '__main__':
    unittest.main()
