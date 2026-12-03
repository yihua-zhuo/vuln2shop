import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.config = {'TESTING': True, 'SECRET_KEY': 'test-only',
                       'DATABASE': str(Path(self.tmp.name) / 'shop.db')}
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def test_search_text_does_not_create_html(self):
        response = self.client.get('/', query_string={'q': '<b>'})
        self.assertNotIn('<b>', response.text,
                         'Search text must not create an HTML element')


if __name__ == '__main__':
    unittest.main()
