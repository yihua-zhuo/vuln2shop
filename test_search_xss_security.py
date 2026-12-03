import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({'TESTING': True,
                               'DATABASE': str(Path(self.tmp.name) / 'shop.db')})
        self.client = self.app.test_client()

    def test_search_query_is_not_rendered_as_markup(self):
        query = '<b>marker</b>'
        response = self.client.get('/', query_string={'q': query})
        self.assertNotIn(query, response.text, 'Search query was rendered as HTML markup')


if __name__ == '__main__':
    unittest.main()
