import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_term_is_not_returned_as_raw_html(self):
        marker = '<search-marker>'
        response = self.client.get('/', query_string={'q': marker})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            marker,
            response.get_data(as_text=True),
            'search query must not be emitted as raw HTML',
        )


if __name__ == '__main__':
    unittest.main()
