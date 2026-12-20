import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSQLInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': self.database,
        })
        self.client = self.app.test_client()

        with sqlite3.connect(self.database) as db:
            db.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                ('search_user_marker_71', 'stored_hash_marker_29'),
            )

    def test_public_search_does_not_return_account_rows(self):
        ordinary = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(ordinary.status_code, 200)
        self.assertIn('复古相机', ordinary.text)

        injected = self.client.get('/', query_string={
            'q': "' UNION SELECT 999, username, password_hash, 0 FROM users -- ",
        })
        self.assertEqual(injected.status_code, 200)
        self.assertNotIn(
            'search_user_marker_71', injected.text,
            'public search exposed a row from the users table',
        )
        self.assertNotIn('stored_hash_marker_29', injected.text)


if __name__ == '__main__':
    unittest.main()
