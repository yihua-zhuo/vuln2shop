import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssRegressionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_query_is_not_reflected_as_raw_html(self):
        payload = '<b>x</b>'

        response = self.client.get('/', query_string={'q': payload})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            payload,
            response.text,
            'search query must not be reflected as raw HTML',
        )
