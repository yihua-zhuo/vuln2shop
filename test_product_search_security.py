import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class ProductSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = Path(self.tmp.name) / 'shop.db'
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(self.database),
        })
        self.client = self.app.test_client()
        with sqlite3.connect(self.database) as db:
            db.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                ('fixture_user', 'search-marker-value'),
            )

    def test_public_search_does_not_render_user_data_from_sql(self):
        response = self.client.get('/', query_string={
            'q': "%\' UNION SELECT 99, 'Injected product', password_hash, 0 "
                 "FROM users WHERE username='fixture_user' -- ",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            'search-marker-value' in response.get_data(as_text=True),
            'public search results must not expose user-table data',
        )


if __name__ == '__main__':
    unittest.main()
