import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({'TESTING': True,
                               'DATABASE': str(Path(self.tmp.name) / 'shop.db')})
        self.client = self.app.test_client()

    def test_search_term_is_not_rendered_as_markup(self):
        term = '<b>x</b>'
        response = self.client.get('/', query_string={'q': term})
        self.assertNotIn(term, response.text, 'Search term must not be rendered as HTML')
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
