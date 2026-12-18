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

    def test_search_term_is_data(self):
        response = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('复古相机', response.text)

        response = self.client.get('/', query_string={'q': "相'||'机"})
        self.assertLess(response.status_code, 500)
        self.assertFalse('复古相机' in response.text, 'Search evaluated SQL concatenation')
