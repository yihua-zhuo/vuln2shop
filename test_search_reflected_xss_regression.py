import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSummaryEscapingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_summary_does_not_render_query_as_html(self):
        query = '<b>search-marker</b>'

        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            query,
            response.get_data(as_text=True),
            'query markup must not be rendered as HTML',
        )


if __name__ == '__main__':
    unittest.main()
