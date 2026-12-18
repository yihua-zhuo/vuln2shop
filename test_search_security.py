import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {'TESTING': True, 'SECRET_KEY': 'test-only',
                  'DATABASE': str(Path(self.tmp.name) / 'shop.db')}
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_sql_syntax_in_search_is_treated_as_literal_text(self):
        response = self.client.get('/', query_string={'q': "' OR 1=1 --"})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            '复古相机', response.text,
            'SQL syntax in q must be treated as literal search text',
        )


if __name__ == '__main__':
    unittest.main()
