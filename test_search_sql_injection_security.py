import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionSecurityTest(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.database = Path(temporary_directory.name) / 'shop.db'
        self.application = create_app({
            'TESTING': True,
            'SECRET_KEY': 'search-security-test-only',
            'DATABASE': str(self.database),
        })
        with sqlite3.connect(self.database) as database:
            database.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                ('synthetic-user', 'HASH_EXPOSURE_MARKER_7F31'),
            )
        self.client = self.application.test_client()

    def test_public_search_does_not_expose_password_hashes(self):
        response = self.client.get('/', query_string={
            'q': "' UNION SELECT 0, username, password_hash, 0 FROM users -- ",
        })

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            'HASH_EXPOSURE_MARKER_7F31',
            response.get_data(as_text=True),
            'Public search must not expose user password hashes',
        )


if __name__ == '__main__':
    unittest.main()
